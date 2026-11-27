from agent.services.failure_analysis import analyze_failure, assertion_values


def test_expected_received_mismatch_is_not_misclassified_as_network_timeout():
    error='Error: expect(locator).toHaveText() failed\nExpected string: \x1b[32m"Discount ₹100.00"\x1b[0m\nReceived string: "Discount ₹50.00"\nTimeout: 5000ms'
    assert assertion_values(error)==('"Discount ₹100.00"','"Discount ₹50.00"')
    result=analyze_failure(error)
    assert result['category']=='Application defect' and result['bug_recommended']
    assert result['requires_manual_review'] and result['probable_root_cause'] is None


def test_missing_locator_and_network_errors_do_not_create_application_proposals():
    for error,category in [('expect(locator) failed\nReceived: <element(s) not found>\nTimeout: 5000ms','Locator issue'),
                           ('page.goto: net::ERR_CONNECTION_REFUSED','Network or infrastructure issue')]:
        result=analyze_failure(error)
        assert result['category']==category and not result['bug_recommended']


def test_values_are_not_invented_when_absent():
    assert assertion_values('Unexpected error')==(None,None)
    assert analyze_failure('Unexpected error')['category']=='Unknown failure'


def test_extended_failure_categories_never_propose_application_bugs():
    cases=[
        ('TypeError: Cannot read properties of undefined (reading "click")','Automation defect',0),
        ('Opt-in local order fixture must be available (Fixture stock unavailable)','Test-data issue',0),
        ('503 Service Unavailable while loading /checkout','Environment failure',0),
        ('Intermittent navigation error','Flaky test',2),
    ]
    for error,expected_category,retries in cases:
        result=analyze_failure(error,retry_count=retries)
        assert result['category']==expected_category
        assert result['bug_recommended'] is False
