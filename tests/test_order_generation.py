import pytest

from agent.services.playwright_generator import PlaywrightCodeGenerator


@pytest.mark.parametrize('title,assertion', [
    ('Verify order history displays only for authenticated customers, newest orders first', 'order-${newer}'),
    ('Verify detailed order information for each order', 'order-item-SKU-101'),
    ('Verify status and date filtering in order history', '2023-12-31'),
    ('Verify invalid order ID handling', 'WRONGID123'),
    ('Cancel Pending Order as Owner', 'data-stock'),
    ('Attempt to Cancel Shipped Order', 'not eligible'),
    ('Cancel Confirmed Order with Missing Reason', 'valueMissing'),
    ('Repeated Cancellation Requests', 'before + 1'),
])
def test_order_case_generation_is_specific_without_shared_reset(title, assertion):
    source = PlaywrightCodeGenerator()._build_order_script({'id': 44}, {'title': title})
    assert assertion in source
    assert '/reset-demo' not in source
    assert '/demo/fixtures/order' in source
    assert 'finally' in source and 'page.request.delete' in source and 'createdFixtures' in source


def test_unknown_order_case_is_not_misrepresented_as_covered():
    assert PlaywrightCodeGenerator()._build_order_script({'id': 44}, {'title': 'Unspecified order scenario'}) is None
