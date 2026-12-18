from decimal import Decimal, ROUND_HALF_UP
from src.tools.common import load, tracked
from src.tools.schemas import EstimateInput

@tracked
def calculate_repair_estimate(damage_type: str, vehicle_type: str, severity: str):
    """Calculate an indicative, repeatable estimate from the JSON rate card."""
    args = EstimateInput(damage_type=damage_type, vehicle_type=vehicle_type, severity=severity)
    card = load('rate_card.json')
    if (args.damage_type not in card['damage_types'] or args.vehicle_type not in card['labour_rate_per_hour']
            or args.severity not in card['severity_multiplier']):
        return {'ok': False, 'error_code': 'VALIDATION_ERROR'}
    item = card['damage_types'][args.damage_type]
    multiplier = Decimal(str(card['severity_multiplier'][args.severity]))
    money = lambda n: float(n.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
    lines = [{'item': name, 'amount': money(Decimal(str(cost))*multiplier)} for name, cost in item['parts'].items()]
    parts = sum(Decimal(str(x['amount'])) for x in lines)
    hours = Decimal(str(item['labour_hours']))
    labour = hours * Decimal(str(card['labour_rate_per_hour'][args.vehicle_type])) * multiplier
    subtotal = parts + labour
    tax = subtotal * Decimal(str(card['tax_rate']))
    return {'ok': True, 'line_items': lines, 'parts': money(parts), 'labour': money(labour),
            'tax': money(tax), 'total': money(subtotal+tax), 'currency': card['currency'],
            'assumptions': ['Indicative only', 'Severity multiplier applies to parts and labour',
                            'Tax applies to parts and labour', 'No deductible or depreciation applied'],
            'rate_card_version': card['version'], 'preliminary': True}
