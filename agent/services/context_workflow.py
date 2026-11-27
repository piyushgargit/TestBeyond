"""Compile administrator-supplied, bounded browser fixture steps to Playwright."""
import json
import re


def compile_fixture(steps,email_domain):
    if not isinstance(steps,list) or not steps:raise ValueError('A verified fixture is required')
    if not isinstance(email_domain,str) or not re.fullmatch(r'[A-Za-z0-9.-]+',email_domain):raise ValueError('Invalid fixture email domain')
    lines=[f"  const fixtureEmail = `qa-fixture-${{Date.now()}}-${{Math.random().toString(36).slice(2)}}@{email_domain}`;"]
    for step in steps:
        if not isinstance(step,dict):raise ValueError('Invalid fixture step')
        op=step.get('op')
        if op=='goto':
            route=step.get('route')
            # Browsers treat backslashes as path separators in special URLs and
            # discard some control characters before parsing. Either can turn
            # an apparently local path into a scheme-relative external URL.
            if (not isinstance(route,str) or not route.startswith('/') or route.startswith('//')
                    or '\\' in route or any(ord(char) < 32 or ord(char) == 127 for char in route)):
                raise ValueError('Fixture routes must be local paths')
            lines.append(f'  await page.goto({json.dumps(route)});');continue
        selector=step.get('selector',{})
        if not isinstance(selector,dict):raise ValueError('Invalid fixture selector')
        if selector.get('label'):
            locator=f"page.getByLabel({json.dumps(selector['label'])}, {{ exact: true }})"
        elif selector.get('role') and selector.get('name'):
            locator=f"page.getByRole({json.dumps(selector['role'])}, {{ name: {json.dumps(selector['name'])}, exact: true }})"
        elif selector.get('test_id') and selector.get('child_role') and selector.get('child_name'):
            locator=f"page.getByTestId({json.dumps(selector['test_id'])}).getByRole({json.dumps(selector['child_role'])}, {{ name: {json.dumps(selector['child_name'])}, exact: true }})"
        else:raise ValueError('Fixture selector is not supported')
        if op=='fill':
            value=step.get('value')
            if not isinstance(value,str):raise ValueError('Fixture fill requires a string value')
            argument='fixtureEmail' if value=='{{unique_email}}' else json.dumps(value)
            lines.append(f'  await {locator}.fill({argument});')
        elif op in ('click','check'):
            lines.append(f'  await {locator}.{op}();')
        else:raise ValueError('Fixture operation is not supported')
    return '\n'.join(lines)
