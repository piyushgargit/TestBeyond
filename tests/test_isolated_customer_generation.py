import pytest
from agent.services.playwright_generator import PlaywrightCodeGenerator


@pytest.mark.parametrize(('method','title'),[
    ('_build_login_script','Successfully log in with valid credentials'),
    ('_build_login_script','Attempt login with invalid credentials'),
    ('_build_login_script','Trigger account lock after five consecutive failed login attempts'),
    ('_build_password_reset_script','Submit password reset request with a registered email'),
    ('_build_password_reset_script','Verify expiration and single-use of a password reset token'),
    ('_build_password_reset_script','Attempt login with old password after reset'),
    ('_build_cart_script','Add available product to cart and increment quantity'),
    ('_build_cart_script','Limit cart quantity to stock availability'),
])
def test_generated_customer_workflows_do_not_reset_or_modify_shared_accounts(method,title):
    source=getattr(PlaywrightCodeGenerator(),method)({'id':1},{'title':title})
    assert source and '/reset-demo' not in source and 'registered_user@test.com' not in source
    assert 'qa.customer@shopease.test' not in source and 'jane.doe@example.com' not in source


def test_invalid_login_case_exercises_failure_not_success_branch():
    source=PlaywrightCodeGenerator()._build_login_script({'id':37},{'title':'Attempt login with invalid credentials'})
    assert "fill('WrongP@ss123')" in source and 'Invalid email or password' in source
    assert "toContainText('Welcome, Jane')" not in source


def test_cart_assertions_cover_badge_and_stock_precondition():
    generator=PlaywrightCodeGenerator()
    add=generator._build_cart_script({'id':41},{'title':'Add available product to cart and increment quantity'})
    limit=generator._build_cart_script({'id':41},{'title':'Limit cart quantity to stock availability'})
    assert "cart-count')).toHaveText('1')" in add and "cart-count')).toHaveText('2')" in add
    assert "stock fixture of five').toBe(5)" in limit
