from src.validation import is_valid_temperature

assert is_valid_temperature(8.5) is True
assert is_valid_temperature(-40) is False
assert is_valid_temperature(None) is False