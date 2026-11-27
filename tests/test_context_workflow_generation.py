from pathlib import Path
import pytest

from agent.services.code_validator import TypeScriptValidator
from agent.services.context_workflow import compile_fixture
from agent.services.playwright_generator import PlaywrightCodeGenerator


def test_fixture_compiler_uses_context_selectors_and_rejects_external_routes():
    steps=[{'op':'goto','route':'/register'},{'op':'fill','selector':{'label':'Email'},'value':'{{unique_email}}'}]
    source=compile_fixture(steps,'example.test')
    assert 'example.test' in source and 'getByLabel("Email"' in source
    with pytest.raises(ValueError):compile_fixture([{'op':'goto','route':'//external.example'}],'example.test')
    for route in ('/\\external.example', '/\n/external.example', '/\t/external.example', '/safe\x7fpath'):
        with pytest.raises(ValueError):compile_fixture([{'op':'goto','route':route}],'example.test')
    with pytest.raises(ValueError):compile_fixture([{'op':'execute','selector':{'label':'X'}}],'example.test')


def test_catalog_generator_uses_context_and_blocks_unverified_modal(tmp_path):
    generator=PlaywrightCodeGenerator()
    generator.application_context={'workflows':{'catalog_search':{'supported':True,'route':'/','search_label':'Find items',
        'submit_button':'Apply','clear_test_id':'clear','known_match':'Widget','empty_message':'No Results Found',
        'first_product_test_id':'item-1','product_selector':'article.item','cart_interaction':'page'}}}
    story={'title':'Catalog keyword lookup'}
    case={'title':'Valid search match','test_data':[{'name':'Search Keyword','value':'Widget'}],'steps':[]}
    source=generator._build_context_workflow_script(story,case)
    assert 'Find items' in source and 'Apply' in source and 'Widget' in source
    case={'title':'Cart continuity','steps':[{'action':'Open the cart modal','expected_result':'Items are visible'}]}
    source=generator._build_context_workflow_script(story,case)
    assert 'test.skip' in source and 'cart modal' in source
    file=tmp_path/'candidate.ts';file.write_text(source,encoding='utf-8')
    validation=TypeScriptValidator.validate_script(str(file))
    assert not validation['valid'] and 'Skipped' in validation['errors']
