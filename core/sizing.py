"""Eficiência do caminho, energia exigida, potência e bateria (M3/M4, B3). Sem Streamlit.

Reproduz o 'M4 GHG CTG Module', linhas 52 a 90 e 159 a 161, a partir dos resultados do M3
(core.energy) e dos parâmetros (P30 via valores efetivos do projeto) e das regras de
`P40_PowertrainSystem` (docs/15, §6). A equalização (laço massa ↔ potência ↔ bateria)
fica no bloco SZ5.

Blocos:
    SZ1  parâmetros e regras (Params, P40)
    SZ2  entradas de estrada de cada motorização e rodada (M3 linhas 5 a 14)
    SZ3  eficiência do caminho e energia exigida (M4 linhas 52 a 87, 159 a 161)
    SZ4  potência e bateria (M4 linhas 69 a 76, 89 e 90)
    SZ5  equalização (laço com a massa)  -- passo 4b
    SZ6  energia de um veículo sem dimensionar (B4: fase de uso fora da equalização)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from core import cycles as cy
from core import energy as en

ORDER = ["ICEV", "HEV", "SHEV", "PHEV", "SPHEV", "BEV"]
KWH_MJ = 3.6     # M4 P4 (M2 ET11): MJ por kWh

# --------------------------------------------------------------------------
# BLOCO SZ1 -- parâmetros e regras
# --------------------------------------------------------------------------


@dataclass
class Params:
    """Valores efetivos dos parâmetros (IDCP -> número ou texto)."""
    values: dict[str, float | str]

    def __call__(self, idcp: str | None, default: float | None = None) -> float:
        if idcp is None:
            if default is None:
                raise KeyError("parametro ausente")
            return default
        v = self.values.get(idcp, default)
        if v is None:
            raise KeyError(idcp)
        return float(v)

    def text(self, idcp: str, default: str = "") -> str:
        v = self.values.get(idcp)
        return default if v is None else str(v)


def load_rules(conn) -> dict[str, dict]:
    cur = conn.execute("SELECT * FROM P40_PowertrainSystem")
    cols = [d[0] for d in cur.description]
    return {r[0]: dict(zip(cols, r)) for r in cur}


def params_from_base(conn) -> Params:
    """Valores padrão de P30 (sem o que o projeto alterou em D08)."""
    vals: dict[str, float | str] = {}
    for idcp, val, txt in conn.execute(
            "SELECT IDCP, DefaultValue, DefaultText FROM P30_ControlParam"):
        vals[idcp] = val if val is not None else txt
    return Params(vals)


@dataclass(frozen=True)
class Road:
    """Coeficientes de estrada do veículo de uma motorização (M4 linhas 147 a 150)."""
    mass_factor: float          # δ
    rolling: float              # fr
    drag: float                 # Cd
    area_m2: float              # área frontal


@dataclass(frozen=True)
class Vehicle:
    """O ICEV de referência (M4 U64, U70) e a estrada de cada motorização (cada uma tem o
    seu veículo; na planilha, a área frontal do ICEV difere da dos demais)."""
    reference_power_kw: float   # potência informada do ICEV de referência (M4 U70)
    displacement_l: float       # cilindrada do ICEV de referência (M4 U64)
    road: dict[str, Road]       # por motorização


# --------------------------------------------------------------------------
# BLOCO SZ3 -- eficiência do caminho (linhas 52 a 60)
# --------------------------------------------------------------------------
def engine_efficiency(rule: str, displacement_l: float, p: Params,
                      family: str | None = None) -> float:
    """Monte Carlo Model AS8 a AS10: diesel; senão GE Compact (cilindrada < CPV35) ou GE.

    `family` ('GE' ou 'Diesel') vem do cenário de combustível da fase de uso (B4, I75); sem
    ela, vale o combustível da análise (X19). Com LPS_METHOD = FromLPS (I77), o HEV é o ICEV
    x LPS e o PHEV é o HEV x LPS da família (Control Panel Z37 = Z35 x Z36, Z39 = Z37 x Z38).
    """
    diesel = (family == "Diesel") if family else p.text("X19").startswith("Diesel")
    if diesel:
        fam = ("X45", "X46", "X47", "X48", "X49")
    elif displacement_l < p("CPV35"):
        fam = ("X35", "X36", "X37", "X38", "X39")
    else:
        fam = ("X40", "X41", "X42", "X43", "X44")
    if p.text("LPS_METHOD", "Separate") == "FromLPS":
        ice = p(fam[0])
        hev = ice * p(fam[1])
        return {"ICEV": ice, "HEV": hev, "PHEV": hev * p(fam[3])}[rule]
    return p({"ICEV": fam[0], "HEV": fam[2], "PHEV": fam[4]}[rule])


def displacement(pt: str, ice_kw: float, ref: Vehicle) -> float:
    """M4 linha 64: o ICEV usa a do veículo; os demais, proporcional à potência a combustão."""
    if pt == "ICEV":
        return ref.displacement_l
    if pt == "BEV":
        return 0.0
    return ice_kw / ref.reference_power_kw * ref.displacement_l


def electric_chain(rule: dict, p: Params) -> float:
    """Da tomada à roda sem transmissão: carga x motor x RTE x eletrônica (M4 Z60)."""
    return p(rule["PlugIDCP"]) * p(rule["MotorEffIDCP"]) * p(rule["RTEIDCP"]) * \
        p(rule["PowerElecIDCP"])


def series_chain(rule: dict, p: Params) -> float:
    """Caminho série: motor x range extender x RTE x eletrônica x gerador (M4 W60)."""
    return p(rule["MotorEffIDCP"]) * p(rule["RangeExtenderIDCP"]) * p(rule["RTEIDCP"]) * \
        p(rule["PowerElecIDCP"]) * p(rule["GeneratorIDCP"])


def path_efficiency(pt: str, rule: dict, p: Params, disp_l: float,
                    family: str | None = None) -> dict[str, float]:
    """Linha 60 e a eficiência do motor a combustão usada (linha 52)."""
    kind = rule["PathKind"]
    eta_ice = engine_efficiency(rule["EngineEffRule"], disp_l, p, family) \
        if rule["EngineEffRule"] else None
    uf = p(rule["UFIDCP"]) if rule["UFIDCP"] else None
    if kind == "Combustion":
        eta = eta_ice
    elif kind == "Series":
        eta = series_chain(rule, p)
    elif kind == "PlugInParallel":
        eta = uf * electric_chain(rule, p) + (1 - uf) * eta_ice
    elif kind == "PlugInSeries":
        eta = uf * electric_chain(rule, p) + (1 - uf) * series_chain(rule, p)
    else:
        eta = electric_chain(rule, p)
    return dict(PathEfficiency=eta, EngineEfficiency=eta_ice, UF=uf)


# --------------------------------------------------------------------------
# BLOCO SZ2 -- entradas de estrada (M3 linhas 5 a 14)
# --------------------------------------------------------------------------
def road_inputs(pt: str, run: str, rule: dict, p: Params, veh: Vehicle,
                operating_mass_kg: float, path_eta: float) -> en.RoadInputs:
    rd = veh.road[pt]
    """EID: inclinação 0. PD: rampa F36 (M3 AD8). Frenagem regenerativa conforme P40
    (RBInEID, RBInPD). Eficiência da frenagem = motor x RTE x eletrônica x gerador x
    transmissão (M3 J10; B3-DIV-03, mantida por decisão do autor)."""
    rb_on = rule["RBInEID"] if run == "EID" else rule["RBInPD"]
    eta_t = p(rule["TransmissionIDCP"])
    rb_use = p(rule["RBUsageIDCP"]) if (rb_on and rule["RBUsageIDCP"]) else 0.0
    rb_eff = (p("X61") * p("X59") * p("X60") * p("X52") * eta_t) if rb_on else 0.0
    return en.RoadInputs(
        mass_kg=operating_mass_kg, eta_transmission=eta_t,
        slope=p("F36") if run == "PD" else 0.0, rb_usage=rb_use, rb_efficiency=rb_eff,
        mass_factor=rd.mass_factor, rolling=rd.rolling, drag=rd.drag, area_m2=rd.area_m2,
        gravity=p("F82", 9.81), air_density=p("F83", 1.1838), system_efficiency=path_eta)


# --------------------------------------------------------------------------
# BLOCO SZ3 (cont.) -- auxiliares e energia exigida (linhas 67, 83, 84, 87, 160)
# --------------------------------------------------------------------------
def auxiliaries(p: Params, uf: float | None) -> dict[str, float]:
    """Linha 160 por motorização."""
    cv, ev = p("X64"), p("X65")
    shev = p("M4P160") * cv
    u = uf or 0.0
    return {"ICEV": cv, "HEV": cv, "SHEV": shev, "PHEV": (1 - u) * cv + u * ev,
            "SPHEV": (1 - u) * shev + u * ev, "BEV": ev, "_cv": cv, "_shev": shev, "_ev": ev}


def idle_energy(pt: str, rule: dict, p: Params, disp_l: float, idle_s: float,
                dist_km: float) -> float:
    """Linha 67: (1 − economia) x M4P67 x (tempo parado/3600) / distância x cilindrada.
    No BEV a planilha usa a economia sem o (1 − …), mas a cilindrada é 0 (Z67 = 0)."""
    if pt == "BEV" or not rule["IdleSavingIDCP"]:
        return 0.0
    return (1 - p(rule["IdleSavingIDCP"])) * (p("M4P67") * (idle_s / 3600) / dist_km) * disp_l


def required_energy(pt: str, rule: dict, p: Params, ei_wheel: float, eta: dict,
                    idle: float, aux: dict) -> dict[str, float]:
    """Linhas 83 (do tanque), 84 (da tomada) e 87 (ponderada pelo UF)."""
    kind = rule["PathKind"]
    uf = eta["UF"]
    tank = plug = None
    if kind == "Combustion":
        tank = ei_wheel / eta["PathEfficiency"] + idle + aux[pt]
    elif kind == "Series":
        tank = ei_wheel / eta["PathEfficiency"] + idle + aux[pt]
    elif kind == "PlugInParallel":
        # modo a combustão com os auxiliares do convencional (X83 usa V160: correto)
        tank = ei_wheel / eta["EngineEfficiency"] + idle + aux["_cv"]
        plug = ei_wheel / electric_chain(rule, p) + aux["_ev"]
    elif kind == "PlugInSeries":
        tank = ei_wheel / series_chain(rule, p) + idle + aux["_shev"]
        plug = ei_wheel / electric_chain(rule, p) + aux["_ev"]
    else:
        plug = ei_wheel / eta["PathEfficiency"] + aux["BEV"]
    if kind in ("PlugInParallel", "PlugInSeries"):
        weighted = tank * (1 - uf) + plug * uf
    else:
        weighted = tank if tank is not None else plug
    return dict(EnergyTankMJkm=tank, EnergyPlugMJkm=plug, EnergyWeightedMJkm=weighted)


# --------------------------------------------------------------------------
# BLOCO SZ4 -- potência e bateria (linhas 69 a 76, 89 e 90)
# --------------------------------------------------------------------------
def margin_factor(veh: Vehicle, icev_required_kw: float) -> float:
    """Folga do ICEV de referência (regra I66): potência informada ÷ exigida na rampa."""
    return veh.reference_power_kw / icev_required_kw


def powers(pt: str, rule: dict, p: Params, required_kw: float, k: float,
           veh: Vehicle) -> dict[str, float]:
    """Linhas 71 (motor a combustão), 72 (elétrico) e 74 (gerador)."""
    chain_series = p(rule["MotorEffIDCP"]) * p(rule["RTEIDCP"]) * p(rule["PowerElecIDCP"]) * \
        p(rule["GeneratorIDCP"]) if rule["MotorEffIDCP"] else None
    ice = ee = gen = 0.0
    if rule["EEPowerRule"] == "Scaled":
        ee = required_kw * k
    if rule["ICEPowerRule"] == "Reference":
        ice = veh.reference_power_kw
    elif rule["ICEPowerRule"] == "Scaled":
        ice = required_kw * k
    elif rule["ICEPowerRule"] == "FromTraction":
        ice = ee / chain_series
    if rule["EEPowerRule"] == "ShareOfICE":
        ee = ice * p(rule["EEShareIDCP"])
    if rule["GenPowerRule"] == "EqualsEE":
        gen = ee
    elif rule["GenPowerRule"] == "EqualsICE":
        gen = ice
    return dict(RequiredPowerKW=required_kw, ReferenceMarginFactor=k, ICEPowerKW=ice,
                EEPowerKW=ee, GeneratorKW=gen)


def battery(pt: str, rule: dict, p: Params, energy: dict) -> dict[str, float]:
    """Linha 73 (kWh) e 76 (autonomia resultante); 89 (km/kWh) e 90 (autonomia elétrica)."""
    br = rule["BatteryRule"]
    out = dict(BatteryRule=br, TargetRangeKm=None, UsableFactor=None, BatteryKWh=0.0,
               ResultRangeKm=0.0, EnergyPlugMJkm=energy["EnergyPlugMJkm"])
    pe = p(rule["PowerElecIDCP"]) if rule["PowerElecIDCP"] else None
    if br == "Range":
        rng, usable = p(rule["BatteryRangeIDCP"]), p(rule["BatteryUsableIDCP"])
        plug = energy["EnergyPlugMJkm"]
        kwh = p(rule["PlugIDCP"]) * math.sqrt(p(rule["RTEIDCP"])) * plug * rng / KWH_MJ / usable
        out.update(TargetRangeKm=rng, UsableFactor=usable, BatteryKWh=kwh,
                   ResultRangeKm=kwh * KWH_MJ * pe / plug)
    elif br == "Parameter":
        kwh = p(rule["BatteryKWhIDCP"])
        # V76: o HEV dá erro na planilha (V84 vazia) e vira 0; W76 usa a energia do tanque
        base = energy["EnergyPlugMJkm"] if pt == "HEV" else energy["EnergyTankMJkm"]
        out.update(BatteryKWh=kwh, ResultRangeKm=(kwh * KWH_MJ * pe / base) if base else 0.0)
    if energy["EnergyPlugMJkm"]:
        out["KmPerKWh"] = KWH_MJ / energy["EnergyPlugMJkm"]
        out["ElectricRangeKm"] = out["BatteryKWh"] * out["KmPerKWh"]
    return out


# --------------------------------------------------------------------------
# Um passo completo sem iterar: dada a massa de cada motorização, energia e dimensionamento
# --------------------------------------------------------------------------
@dataclass
class Step:
    norm: str
    results: dict[str, dict] = field(default_factory=dict)


def size_once(conn_or_data, p: Params, veh: Vehicle, masses: dict[str, float],
              *, norm: str | None = None, rules: dict | None = None,
              cycles: dict | None = None, norms: dict | None = None,
              ice_power_guess: dict[str, float] | None = None) -> Step:
    """Energia (EID e PD) e dimensionamento das seis motorizações, com as massas dadas
    (massa em operação, linha 79). `ice_power_guess` dá a potência a combustão usada para a
    cilindrada dos híbridos (linha 64), que na planilha é a da própria iteração."""
    if rules is None:
        rules = load_rules(conn_or_data)
    if cycles is None:
        cycles = cy.load_cycles(conn_or_data)
    if norms is None:
        norms = cy.load_norms(conn_or_data, {k: v for k, v in p.values.items()
                                             if isinstance(v, (int, float))})
    norm = norm or p.text("X31", "NBR")
    step = Step(norm)
    del ice_power_guess          # a cilindrada sai da potência da própria passada (abaixo)
    # 1) energia no ciclo (EID) e potência exigida (PD): não dependem da eficiência do
    #    caminho, que só entra na linha 42 do M3 (do tanque à roda), refeita no passo 3
    eids, pds = {}, {}
    for pt in ORDER:
        rule = rules[pt]
        eids[pt] = en.norm_summary(cycles, norms[norm], road_inputs(
            pt, "EID", rule, p, veh, masses[pt], 1.0))
        pds[pt] = en.norm_summary(cycles, norms[norm], road_inputs(
            pt, "PD", rule, p, veh, masses[pt], 1.0))
    # 2) potências (linhas 69 a 74), com a folga do ICEV de referência (I66)
    k = margin_factor(veh, pds["ICEV"]["MaxPowerKW"])
    pw = {pt: powers(pt, rules[pt], p, pds[pt]["MaxPowerKW"], k, veh) for pt in ORDER}
    # 3) cilindrada (linha 64), eficiência do caminho (52 a 60), energia exigida (83 a 87)
    idle_s, dist_km = eids["ICEV"]["IdleTimeS"], eids["ICEV"]["DistanceKm"]   # M4 P65, P66
    etas = {}
    for pt in ORDER:
        disp = displacement(pt, pw[pt]["ICEPowerKW"], veh)
        etas[pt] = (path_efficiency(pt, rules[pt], p, disp), disp)
    aux = auxiliaries(p, etas["PHEV"][0]["UF"])
    for pt in ORDER:
        rule = rules[pt]
        eta, disp = etas[pt]
        e = eids[pt]
        e["EnergyPTW"] = e["EIWheel"] / eta["PathEfficiency"]
        e["FuelEconomyKmKWh"] = KWH_MJ / e["EnergyPTW"]
        idle = idle_energy(pt, rule, p, disp, idle_s, dist_km)
        energy = required_energy(pt, rule, p, e["EIWheel"], eta, idle, aux)
        bat = battery(pt, rule, p, energy)
        eta_t = p(rule["TransmissionIDCP"])
        apparent = e["EIWheel"] * eta_t * e["RBImpact"] / energy["EnergyWeightedMJkm"]
        step.results[pt] = dict(
            OperatingMassKg=masses[pt], Displacement=disp, IdleEnergy=idle,
            Auxiliaries=aux[pt], EID=e, PD=pds[pt], ApparentEfficiency=apparent,
            PathEfficiencyWithTransmission=eta["PathEfficiency"] * eta_t,
            **eta, **energy, **pw[pt], **{f"Bat_{k2}": v for k2, v in bat.items()})
    return step


# --------------------------------------------------------------------------
# BLOCO SZ5 -- equalização: laço massa -> energia e potência -> potência e bateria -> massa
#   A planilha resolve a referência circular pelo cálculo iterativo do Excel (50 iterações,
#   variação 0,01). Aqui: ponto fixo, até a maior variação relativa entre duas passadas
#   (massa, potências e bateria de todas as motorizações) ficar <= tol, no máximo max_iter
#   passadas (decisão 3 do autor: 1e-6 e 100). Sem convergir, devolve NotConverged (I68).
# --------------------------------------------------------------------------
SIZED_KEYS = ("ICEPowerKW", "EEPowerKW", "GeneratorKW", "Bat_BatteryKWh")


def additional_mass(pt: str, rule: dict, p: Params) -> float:
    """Massa adicional em operação (I70): Standard = M4P78 para todas; Separate = motorista
    + tanque x enchimento x densidade do combustível considerado (X19); BEV sem combustível."""
    if p.text("AM_METHOD", "Standard") != "Separate":
        return p("M4P78")
    fuel = 0.0
    if rule.get("TankVolumeIDCP"):
        dens = {"Ethanol E100": "AM_DENS_E100", "Gasoline E30": "AM_DENS_E30",
                "Diesel B15": "AM_DENS_B15", "Gas VMB B0": "AM_DENS_GAS"}
        idcp = dens.get(p.text("X19", "Ethanol E100"), "AM_DENS_E100")
        fuel = p(rule["TankVolumeIDCP"]) * p("AM_FUELFILL") * p(idcp)
    return p("AM_DRIVER") + fuel


def _rel(a: float, b: float) -> float:
    m = max(abs(a), abs(b))
    return 0.0 if m == 0 else abs(a - b) / m


def equalize(size_fn, mass_fn, start_masses: dict[str, float], *, tol: float = 1e-6,
             max_iter: int = 100) -> dict:
    """Ponto fixo genérico.

    size_fn(masses) -> Step          (energia e dimensionamento com as massas em operação)
    mass_fn(pt, result) -> float     (massa em operação da motorização com o novo
                                      dimensionamento: massa do veículo + adicional)
    Devolve {status, iterations, log, step, masses}. O log tem uma linha por passada e por
    motorização (C22).
    """
    masses = dict(start_masses)
    log: list[dict] = []
    prev = None
    status = "NotConverged"
    step = None
    for it in range(1, max_iter + 1):
        step = size_fn(masses)
        new_masses = {pt: mass_fn(pt, step.results[pt]) for pt in step.results}
        cur = {pt: (new_masses[pt],) + tuple(step.results[pt][k] or 0.0 for k in SIZED_KEYS)
               for pt in step.results}
        change = 0.0
        if prev is not None:
            change = max(_rel(a, b) for pt in cur for a, b in zip(cur[pt], prev[pt]))
        change = max(change, max(_rel(new_masses[pt], masses[pt]) for pt in masses))
        for pt, r in step.results.items():
            log.append(dict(Iteration=it, IDVPT=pt, OperatingMassKg=masses[pt],
                            ICEPowerKW=r["ICEPowerKW"], EEPowerKW=r["EEPowerKW"],
                            GeneratorKW=r["GeneratorKW"], BatteryKWh=r["Bat_BatteryKWh"],
                            MaxRelChange=change))
        prev, masses = cur, new_masses
        if change <= tol:
            status = "Converged"
            break
    for row in log:
        row["Status"] = "Iterating"
    if log:
        for row in log[-len(step.results):]:
            row["Status"] = status
    return dict(status=status, iterations=it, log=log, step=step, masses=masses, tolerance=tol)


# --------------------------------------------------------------------------
# BLOCO SZ6 -- energia de um veículo sem dimensionar (B4)
#   Para a fase de uso dos casos que não passam pela equalização: comparação equalizada com o
#   dimensionamento gravado e comparação livre (decisão do autor, B4 D6). Mesmas contas do
#   size_once (linhas 52 a 87), com a massa, a estrada e a cilindrada do próprio veículo.
# --------------------------------------------------------------------------
def energy_for_vehicle(pt: str, rule: dict, p: Params, road: Road, mass_kg: float,
                       displacement_l: float, *, cycles: dict, norms: dict,
                       norm: str | None = None) -> dict:
    norm = norm or p.text("X31", "NBR")
    veh = Vehicle(reference_power_kw=0.0, displacement_l=displacement_l, road={pt: road})
    eid = en.norm_summary(cycles, norms[norm], road_inputs(pt, "EID", rule, p, veh, mass_kg, 1.0))
    pd = en.norm_summary(cycles, norms[norm], road_inputs(pt, "PD", rule, p, veh, mass_kg, 1.0))
    eta = path_efficiency(pt, rule, p, displacement_l)
    aux = auxiliaries(p, p(rule["UFIDCP"]) if rule["UFIDCP"] else p("X30", 0.0))
    idle = idle_energy(pt, rule, p, displacement_l, eid["IdleTimeS"], eid["DistanceKm"])
    energy = required_energy(pt, rule, p, eid["EIWheel"], eta, idle, aux)
    return dict(OperatingMassKg=mass_kg, Displacement=displacement_l, IdleEnergy=idle,
                Auxiliaries=aux[pt], EID=eid, PD=pd, RequiredPowerKW=pd["MaxPowerKW"],
                **eta, **energy)
