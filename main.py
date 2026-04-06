from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# ==============================
# VALIDATION MODULE
# ==============================

def validate_data(data):
    visitors = data["visitors"]
    leads = data["leads"]
    customers = data["customers"]

    if visitors <= 0:
        raise ValueError("Visitors must be > 0")

    if leads < 0 or customers < 0:
        raise ValueError("Leads/Customers cannot be negative")

    if leads > visitors:
        raise ValueError("Leads cannot exceed visitors")

    if customers > leads:
        raise ValueError("Customers cannot exceed leads")


# ==============================
# METRIC MODULE
# ==============================

def calculate_metrics(data):
    visitors = data["visitors"]
    leads = data["leads"]
    customers = data["customers"]

    cvr = leads / visitors if visitors > 0 else 0
    close_rate = customers / leads if leads > 0 else 0

    return {
        "cvr": cvr,
        "close_rate": close_rate
    }


# ==============================
# CONFIDENCE MODULE
# ==============================

def calculate_confidence(data, metrics):
    score = 1.0

    if data["tracking"] == "low":
        score -= 0.3

    if data["self_confidence"] == "low":
        score -= 0.2

    if metrics["close_rate"] > 0.8:
        score -= 0.2

    if score < 0:
        score = 0

    return round(score, 2)


# ==============================
# BOTTLENECK DETECTION
# ==============================

def detect_bottleneck(data, metrics):
    visitors = data["visitors"]
    leads = data["leads"]
    cvr = metrics["cvr"]
    close_rate = metrics["close_rate"]

    if visitors < 100:
        return "acquisition"

    if visitors >= 100 and cvr < 0.05:

        if ("instagram" in data["channels"] or "social" in data["channels"]) and cvr < 0.02:
            return "acquisition"

        return "conversion"

    if leads >= 50 and close_rate < 0.2:
        return "sales"

    if leads > 0 and close_rate >= 0.2:
        return "retention"

    return "unknown"


# ==============================
# CAUSE ENGINE
# ==============================

def detect_cause(data, bottleneck):
    objections = data["objections"]
    channels = data["channels"]

    if bottleneck == "conversion":

        if "price" in objections:
            return "Weak value perception"

        if "time" in objections:
            return "Trust / decision friction"

        return "Messaging or UX issue"

    if bottleneck == "acquisition":

        if "instagram" in channels or "social" in channels:
            return "Low intent audience / wrong targeting"

        return "Insufficient traffic"

    if bottleneck == "sales":
        return "Weak closing or pricing structure"

    if bottleneck == "retention":
        return "Weak retention system"

    return "General inefficiency"


# ==============================
# CAPACITY ADJUSTMENT
# ==============================

def adjust_for_capacity(bottleneck, data):
    if data["capacity"] == "high" and bottleneck == "acquisition":
        return "monetization"

    return bottleneck


# ==============================
# ACTION ENGINE
# ==============================

def get_actions(bottleneck):
    if bottleneck == "conversion":
        return [
            "Improve value proposition",
            "Increase trust (branding, reviews)",
            "Improve UX / store experience"
        ]

    if bottleneck == "acquisition":
        return [
            "Refine targeting",
            "Improve channel quality",
            "Test new acquisition channels"
        ]

    if bottleneck == "sales":
        return [
            "Improve closing process",
            "Adjust pricing strategy",
            "Improve customer interaction"
        ]

    if bottleneck == "retention":
        return [
            "Improve customer experience",
            "Build repeat purchase system",
            "Introduce follow-ups"
        ]

    if bottleneck == "monetization":
        return [
            "Increase pricing",
            "Improve AOV",
            "Optimize revenue per customer"
        ]

    return ["Investigate further"]


# ==============================
# CONTEXT BUILDER
# ==============================

def build_context(data, result):
    context = {}

    context["business_type"] = "Premium clothing brand"
    context["bottleneck"] = result["bottleneck"]
    context["cause"] = result["cause"]

    signals = []

    if "instagram" in data["channels"] or "social" in data["channels"]:
        signals.append("High reliance on social media (low-intent traffic)")

    if result["metrics"]["cvr"] < 0.02:
        signals.append("Very low conversion rate")

    if "price" in data["objections"]:
        signals.append("Customers are price-sensitive")

    if "time" in data["objections"]:
        signals.append("Customers take long to decide")

    if data.get("location_issue"):
        signals.append("Store location does not match target audience")

    if data.get("decision_delay"):
        signals.append("Long decision cycle (1–2 weeks)")

    if data.get("financial_constraint"):
        signals.append("Growth limited by financial capacity")

    context["key_signals"] = signals

    constraints = []

    if data["tracking"] == "low":
        constraints.append("Limited data tracking")

    if data["capacity"] in ["low", "medium"]:
        constraints.append("Limited financial capacity")

    if data.get("financial_constraint"):
        constraints.append("Cannot aggressively scale investments")

    context["constraints"] = constraints

    context["goal"] = "Increase revenue"

    return context


# ==============================
# WEEKLY PLAN ENGINE
# ==============================

def build_plan():
    return [
        "Week 1: Fix biggest issue",
        "Week 2: Improve system",
        "Week 3: Test improvements",
        "Week 4: Optimize and scale"
    ]


# ==============================
# MAIN ENGINE
# ==============================

def run_engine(data):
    validate_data(data)

    metrics = calculate_metrics(data)

    bottleneck = detect_bottleneck(data, metrics)

    bottleneck = adjust_for_capacity(bottleneck, data)

    cause = detect_cause(data, bottleneck)

    confidence = calculate_confidence(data, metrics)

    actions = get_actions(bottleneck)

    plan = build_plan()

    context = build_context(data, {
        "bottleneck": bottleneck,
        "cause": cause,
        "metrics": metrics
    })

    return {
        "bottleneck": bottleneck,
        "cause": cause,
        "confidence": confidence,
        "metrics": metrics,
        "actions": actions,
        "plan": plan,
        "context": context
    }


# ==============================
# INPUT MODEL
# ==============================

class InputData(BaseModel):
    visitors: int
    leads: int
    customers: int
    revenue: int

    channels: list
    objections: list

    capacity: str
    tracking: str
    self_confidence: str

    location_issue: bool
    decision_delay: bool
    financial_constraint: bool


# ==============================
# API
# ==============================

@app.post("/analyze")
def analyze(data: InputData):
    return run_engine(data.dict())