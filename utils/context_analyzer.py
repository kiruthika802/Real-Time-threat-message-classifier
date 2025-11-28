# context-aware heuristics
def is_money_confirmation(text: str) -> bool:
    t = text.lower()
    money_keywords = ['paid','sent','transferred','received','payment','paid you','i paid','i have sent','i transferred']
    contains_money = any(c.isdigit() for c in t) or 'lakh' in t or 'rs' in t or '₹' in t
    return any(k in t for k in money_keywords) and contains_money

def contains_spam_pattern(text: str) -> bool:
    t = text.lower()
    spam_markers = ['win','free','claim','congrat','lottery','click','install','earn','get rich','limited offer','apply now','loan','prize','recharge','verify your bank','account will be blocked','urgent','limited time']
    return any(p in t for p in spam_markers)
