"""Educational content: Rule-Based AI vs Machine Learning + limitations."""

COMPARISON_ROWS = [
    ("Definition", "Intelligence built from explicit IF–THEN rules written by humans.",
     "Algorithms that learn patterns from data instead of being hand-programmed."),
    ("How decisions are produced", "A rule engine matches facts against the rule base; the matching rule fires.",
     "A trained model applies learned weights/structures to new inputs."),
    ("Knowledge representation", "Symbolic rules in a knowledge base (e.g. IF score >= 70 THEN grade = A).",
     "Numeric parameters / trees / gradients learned from examples."),
    ("Source of knowledge", "Domain experts encode what they know.",
     "Historical labelled examples."),
    ("Handling new information", "Weak: unseen cases need new hand-written rules.",
     "Stronger: generalises to cases similar to training data."),
    ("Learning capability", "None by itself — it does not improve with experience.",
     "Core strength — performance improves with more/better data."),
    ("Interpretability", "Very high: every decision can be traced to a specific rule.",
     "Varies: decision trees are readable; deep models are largely opaque."),
    ("Flexibility", "Low: brittle outside its rule coverage; conflicting rules are hard to resolve.",
     "Higher within the data distribution; degrades on distribution shift."),
    ("Maintenance", "Rules multiply and interact; updates ripple through the rule base.",
     "Retrain on new data; monitor drift; needs data pipelines."),
    ("Data needed", "No training data needed — needs expert knowledge.",
     "Needs representative, labelled data; biased data -> biased model."),
    ("Typical failure mode", "Rule gaps/conflicts; silent failure on unhandled cases.",
     "Overfitting, bias, poor performance on unseen distributions."),
    ("IDSL example", "Grading engine: IF 70 <= score <= 100 THEN grade A.",
     "Decision tree trained on past scores/attendance predicting outcomes (ML demo page)."),
]

LIMITATIONS = [
    {
        "title": "1. Limited Flexibility (Brittleness)",
        "explanation": (
            "A rule-based system only knows what its rules cover. When the real world produces a case "
            "that matches no rule — or matches several conflicting rules — the system cannot reason its "
            "way out; it simply fails or behaves unpredictably. There is no graded 'common sense' "
            "fallback unless a human anticipates the case and writes another rule."),
        "example": (
            "If IDSL's grading policy only handled integer scores, a score of 69.5 would fall between "
            "the B (60–69) and A (70–100) bands. A human marker would round sensibly; a rigid rule set "
            "without a boundary rule would produce no grade at all."),
        "mitigation": "Keep the policy complete (no gaps), validate inputs, add explicit default/fallback rules, and escalate uncovered cases to a human.",
    },
    {
        "title": "2. Difficult Maintenance as Rules Grow",
        "explanation": (
            "Rules interact. Changing one boundary can silently change the behaviour of rules that "
            "depend on it, create overlaps, or contradict another rule. As the rule base grows, "
            "understanding which rule fired — and why — requires tracing an ever-larger web of logic, "
            "so changes become slow, risky and regression-prone."),
        "example": (
            "Suppose a university changes its pass mark from 40 to 45 and adds a 'borderline' band. "
            "Without central policy configuration, every IF-statement mentioning 40, 44 or 45 across "
            "the codebase must be found and updated consistently — an error-prone edit."),
        "mitigation": "Store boundaries in one validated configuration (as IDSL does), keep rules small and named, and regression-test every policy change.",
    },
    {
        "title": "3. Lack of Automatic Learning and Adaptation",
        "explanation": (
            "Rule-based systems do not learn from experience. If the environment changes — new score "
            "distributions, new traffic patterns, new exam formats — the rules remain frozen until a "
            "human updates them. Performance can drift away from reality with no self-correction."),
        "example": (
            "If a cohort's scores shift because a paper became easier, the fixed A–F boundaries still "
            "apply mechanically. A learning system could notice the distribution shift and flag that "
            "the boundaries may no longer discriminate performance as intended."),
        "mitigation": "Monitor outcomes, review the policy periodically, and — where appropriate — complement rules with a clearly separated ML component (never disguised as rules).",
    },
]

RB_DEFINITION = (
    "Rule-Based AI (a form of symbolic / expert-system AI) represents knowledge as explicit "
    "IF–THEN rules. An inference engine matches the current facts against the rules; when a "
    "rule's conditions are satisfied, its conclusion is asserted. The IDSL grading engine is "
    "exactly this: IF 70 ≤ score ≤ 100 THEN grade = A, remark = Excellent."
)
ML_DEFINITION = (
    "Machine Learning represents knowledge implicitly in a model fitted to data. Instead of "
    "hand-writing the mapping from inputs to outputs, the algorithm searches for patterns in "
    "labelled examples and generalises them to new cases. The IDSL ML demo page trains a "
    "decision tree on historical records — a genuinely learned model, kept separate from the "
    "rule-based grader."
)
