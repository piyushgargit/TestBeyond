import pytest

from agent.services.playwright_generator import PlaywrightCodeGenerator


@pytest.mark.parametrize('title,assertion', [
    ('Successful Checkout with Valid Details and COD Payment', 'data-stock'),
    ('Checkout Failure with Invalid Postal Code', 'postal-error'),
    ('Verify Checkout Process Handles Empty Cart Appropriately', 'Cart is empty'),
    ('Order Summary Verification', 'Subtotal ₹1282.00'),
])
def test_checkout_case_generation_is_specific_and_does_not_reset_shared_data(title, assertion):
    generator = PlaywrightCodeGenerator()
    source = generator._build_checkout_script({'id': 42}, {'id': 1, 'title': title})
    assert assertion in source
    assert '/reset-demo' not in source


def test_unknown_checkout_case_is_not_misrepresented_as_covered():
    generator = PlaywrightCodeGenerator()
    assert generator._build_checkout_script({'id': 42}, {'id': 1, 'title': 'Unspecified checkout scenario'}) is None


def test_successful_checkout_restores_its_own_inventory_after_assertions():
    source=PlaywrightCodeGenerator()._build_checkout_script({'id':42},{'id':79,'title':'Successful Checkout with Valid Details and COD Payment'})
    assert 'finally' in source and 'Automated demo cleanup' in source
    assert "String(firstStock - 1)" in source and "String(firstStock)" in source
