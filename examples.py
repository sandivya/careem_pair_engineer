"""Demo snippets for the WorkOS Pair Engineer prototype."""

EXAMPLES = {
    "Python: messy pricing logic": {
        "language": "Python",
        "intent": "Calculate a delivery order total using subtotal, city, customer tier, and surge conditions.",
        "code": '''def calc(order):
    try:
        total = order["subtotal"]
        if order["city"] == "dubai":
            total = total + 7
        else:
            total = total + 5

        if order["tier"] == "gold":
            total = total - total * .1
        if order["tier"] == "silver":
            total = total - total * .05

        if order.get("surge") == True:
            total = total + 12

        order["total"] = total
        return order
    except:
        return {"total": 0}''',
    },
    "TypeScript: brittle API handler": {
        "language": "TypeScript",
        "intent": "Handle a request that creates a support ticket from customer input.",
        "code": '''export async function handler(req, res) {
  const body = req.body;
  const user = await db.users.findOne({ id: body.userId });

  if (!user) {
    res.status(200).json({ ok: false });
    return;
  }

  const ticket = await db.tickets.insert({
    userId: body.userId,
    message: body.message,
    priority: body.priority || "normal",
    createdAt: new Date().toString()
  });

  await email.send(user.email, "Ticket created", body.message);
  res.json({ ok: true, ticket });
}''',
    },
    "Python: cleaner utility": {
        "language": "Python",
        "intent": "Normalize customer tags for storage and comparison.",
        "code": '''from typing import Iterable


def normalize_tags(tags: Iterable[str]) -> list[str]:
    normalized = []
    seen = set()

    for tag in tags:
        value = tag.strip().lower()
        if value and value not in seen:
            normalized.append(value)
            seen.add(value)

    return normalized''',
    },
}

