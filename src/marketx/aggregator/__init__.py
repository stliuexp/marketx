from marketx.schemas import Note, Features
from marketx.config import Config
from marketx.aggregator.heat import aggregate_heat
from marketx.aggregator.sellpoints import aggregate_sellpoints
from marketx.aggregator.preferences import aggregate_preferences
from marketx.aggregator.pricing import aggregate_pricing
from marketx.aggregator.persona import aggregate_persona

def aggregate(notes: list[Note], features: list[Features], cfg: Config) -> dict:
    heat = aggregate_heat(notes, features, cfg.report)
    sell = aggregate_sellpoints(notes, features, cfg.report)
    pref = aggregate_preferences(features, cfg.report)
    price = aggregate_pricing(features, cfg.report)
    pers = aggregate_persona(features, cfg.report)
    coverages = {
        "sellpoints": sell["coverage"], "preferences": pref["coverage"],
        "pricing": price["coverage"], "persona": pers["coverage"],
    }
    return {
        "heat": heat, "sellpoints": sell, "preferences": pref,
        "pricing": price, "persona": pers,
        "meta": {"sample_size": len(notes), "coverages": coverages},
    }
