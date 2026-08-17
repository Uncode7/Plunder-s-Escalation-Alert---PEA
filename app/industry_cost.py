from __future__ import annotations

from dataclasses import dataclass


SCC_SURCHARGE_PCT = 4.0
NPC_FACILITY_TAX_PCT = 0.25
ALPHA_CLONE_TAX_PCT = 0.25


@dataclass(frozen=True)
class IndustryJobFee:
    eiv: float
    system_cost_index: float
    structure_cost_reduction_pct: float
    facility_tax_pct: float
    scc_surcharge_pct: float
    alpha_clone_tax_pct: float
    total: float


def industry_job_installation_fee(
    estimated_item_value: float,
    system_cost_index: float,
    *,
    structure_cost_reduction_pct: float = 0.0,
    facility_tax_pct: float = 0.0,
    scc_surcharge_pct: float = SCC_SURCHARGE_PCT,
    alpha_clone_tax_pct: float = 0.0,
) -> IndustryJobFee:
    """Calculate the current EVE industry installation fee.

    TIF = EIV * ((SCI * structure multiplier) + facility tax + SCC + alpha)

    Percent arguments are expressed as human percentages (for example 4.0 for
    4%). The system cost index is already a 0..1 fraction as returned by ESI.
    PEARL's Industrialist view defaults alpha tax to zero because it does not
    currently know the clone state of the selected character.
    """
    eiv = max(0.0, float(estimated_item_value or 0.0))
    sci = max(0.0, float(system_cost_index or 0.0))
    reduction = max(0.0, min(100.0, float(structure_cost_reduction_pct or 0.0)))
    facility = max(0.0, float(facility_tax_pct or 0.0))
    scc = max(0.0, float(scc_surcharge_pct or 0.0))
    alpha = max(0.0, float(alpha_clone_tax_pct or 0.0))
    structure_multiplier = max(0.0, 1.0 - reduction / 100.0)
    total = eiv * ((sci * structure_multiplier) + facility / 100.0 + scc / 100.0 + alpha / 100.0)
    return IndustryJobFee(
        eiv=eiv,
        system_cost_index=sci,
        structure_cost_reduction_pct=reduction,
        facility_tax_pct=facility,
        scc_surcharge_pct=scc,
        alpha_clone_tax_pct=alpha,
        total=max(0.0, total),
    )
