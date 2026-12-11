from decimal import Decimal, ROUND_HALF_UP

def calculate_fee(amount: Decimal):
    amount = Decimal(amount)
    if amount.is_nan() or amount < 10 or amount > 1000:
        raise ValueError("Amount must be between $10 and $1,000.")
    
    fee =  amount*Decimal("0.03")
    if fee < 2:
        fee = Decimal("2")

    fee_in_cents = int(fee*100 + Decimal("0.5"))
    fee = Decimal(fee_in_cents) /100
    return fee, amount + fee



