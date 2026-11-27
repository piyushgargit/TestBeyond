import pytest

from agent.services.playwright_generator import PlaywrightCodeGenerator


@pytest.mark.parametrize('title,assertion', [
    ('Apply valid SAVE10 discount coupon successfully', 'SAVE1000'),
    ('Verify non-qualification of SAVE10 coupon under subtotal boundary', 'SAVE999'),
    ('Handle application of invalid or expired coupons', 'EXPIRED500'),
    ('Test multiple applications of the valid coupon', 'SAVE1500'),
    ('Remove applied coupon and verify total restoration', 'SAVE500'),
    ('Total never becomes negative when multiple discounts applied', 'SAVE4000'),
])
def test_coupon_generation_preserves_scenario_and_never_resets_shared_data(title, assertion):
    source = PlaywrightCodeGenerator()._build_coupon_script({'id': 43}, {'id': 1, 'title': title})
    assert assertion in source
    assert '/reset-demo' not in source


def test_unknown_coupon_case_is_not_misrepresented_as_covered():
    assert PlaywrightCodeGenerator()._build_coupon_script({'id': 43}, {'title': 'Unspecified coupon scenario'}) is None
