import os
import unittest
from testit_python_commons.utils.html_escape_utils import HtmlEscapeUtils


class SampleData:
    def __init__(self, name="Test Name", description="<script>alert('xss')</script>"):
        self.name = name
        self.description = description
        self.tags = ["<tag>", "normal_tag"]


class SampleExternalIdsData:
    def __init__(self):
        self.external_id = "<test>"
        self.externalId = "<test-camel>"
        self.auto_test_external_id = "<auto-test>"
        self.autoTestExternalId = "<auto-test-camel>"
        self.description = "<script>alert('xss')</script>"


class TestHtmlEscapeUtils(unittest.TestCase):

    def test_escape_html_tags_basic(self):
        """Test basic HTML tag escaping"""
        text = "Hello <script>alert('test')</script> world"
        result = HtmlEscapeUtils.escape_html_tags(text)
        expected = "Hello &lt;script&gt;alert('test')&lt;/script&gt; world"
        self.assertEqual(result, expected)

    def test_escape_html_tags_no_html_content(self):
        """Test that strings without HTML tags are returned unchanged"""
        text = "Just plain text without any tags"
        result = HtmlEscapeUtils.escape_html_tags(text)
        self.assertEqual(result, text)  # Should be identical object
        
        text_with_empty_brackets = "Text with & symbols and other <> but not HTML tags"
        result = HtmlEscapeUtils.escape_html_tags(text_with_empty_brackets)
        # This should remain unchanged because <> is not a valid HTML tag
        self.assertEqual(result, text_with_empty_brackets)


    def test_escape_html_tags_none(self):
        """Test handling of None input"""
        result = HtmlEscapeUtils.escape_html_tags(None)
        self.assertIsNone(result)

    def test_escape_html_tags_no_double_escaping(self):
        """Test that already escaped characters are not double-escaped"""
        text = "Already &lt;escaped&gt; and <not_escaped>"
        result = HtmlEscapeUtils.escape_html_tags(text)
        expected = "Already &lt;escaped&gt; and &lt;not_escaped&gt;"
        self.assertEqual(result, expected)

    def test_escape_html_tags_various_tags(self):
        """Test escaping of various HTML tag types"""
        test_cases = [
            ("<div>content</div>", "&lt;div&gt;content&lt;/div&gt;"),
            ("<img src='test.jpg'/>", "&lt;img src='test.jpg'/&gt;"),
            ("<br>", "&lt;br&gt;"),
            ("<span class='test'>text</span>", "&lt;span class='test'&gt;text&lt;/span&gt;"),
            ("No tags here", "No tags here"),  # Should remain unchanged
            ("<>", "<>"),  # Empty angle brackets - should remain unchanged
            ("< >", "< >"),  # Spaced angle brackets - should remain unchanged
        ]
        
        for input_text, expected in test_cases:
            with self.subTest(input_text=input_text):
                result = HtmlEscapeUtils.escape_html_tags(input_text)
                self.assertEqual(result, expected)

    def test_escape_html_in_object(self):
        """Test HTML escaping in object attributes"""
        test_obj = SampleData()
        result = HtmlEscapeUtils.escape_html_in_object(test_obj)
        
        self.assertEqual(result.name, "Test Name")  # No escaping needed
        self.assertEqual(result.description, "&lt;script&gt;alert('xss')&lt;/script&gt;")  # Escaped
        self.assertEqual(result.tags[0], "&lt;tag&gt;")  # Escaped
        self.assertEqual(result.tags[1], "normal_tag")  # No escaping needed

    def test_escape_html_in_object_skips_external_id_fields(self):
        """Test that externalId fields are not escaped"""
        test_obj = SampleExternalIdsData()
        result = HtmlEscapeUtils.escape_html_in_object(test_obj)

        self.assertEqual(result.external_id, "<test>")
        self.assertEqual(result.externalId, "<test-camel>")
        self.assertEqual(result.auto_test_external_id, "<auto-test>")
        self.assertEqual(result.autoTestExternalId, "<auto-test-camel>")
        self.assertEqual(result.description, "&lt;script&gt;alert('xss')&lt;/script&gt;")

    def test_escape_preserves_pytest_dumps_and_escapes_xss(self):
        """XSS tags escape; pytest object dumps / <module> / -> stay raw (TMS header)."""
        dump = (
            "self = <tests.api.TestFindPerson object at 0x7f7580519b90>\n"
            "def bk_user_with_yo(self, api_clients: ApiClients) -> UserData:\n"
            ">       operators.iapi_bk.perform_iapi_user_registration(\n"
            'File "<stdin>", line 1, in <module>'
        )
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(dump), dump)
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags('<script>alert(1)</script>'),
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )
        mixed = 'self = <Foo object at 0x1> and <script>x</script>'
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags(mixed),
            "self = <Foo object at 0x1> and &lt;script&gt;x&lt;/script&gt;",
        )

    def test_escape_html_in_object_list(self):
        """Test HTML escaping in list of objects"""
        test_list = [
            SampleData("First", "<div>content</div>"),
            SampleData("Second", "<span>more</span>")
        ]
        result = HtmlEscapeUtils.escape_html_in_object_list(test_list)
        
        self.assertEqual(result[0].description, "&lt;div&gt;content&lt;/div&gt;")
        self.assertEqual(result[1].description, "&lt;span&gt;more&lt;/span&gt;")

    def test_escape_html_in_object_accepts_list(self):
        """Bulk send path passes a list — must escape each item, not no-op."""
        test_list = [
            SampleData("First", "<script>alert(1)</script>"),
            SampleData("Second", "<img src=x onerror=alert(1)>"),
        ]
        result = HtmlEscapeUtils.escape_html_in_object(test_list)

        self.assertEqual(result[0].description, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertEqual(result[1].description, "&lt;img src=x onerror=alert(1)&gt;")

    def test_escape_html_in_list_of_strings(self):
        tags = ["<script>alert(1)</script>", "safe", "<b>x</b>"]
        result = HtmlEscapeUtils.escape_html_in_object(tags)

        self.assertEqual(result[0], "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertEqual(result[1], "safe")
        self.assertEqual(result[2], "&lt;b&gt;x&lt;/b&gt;")

    def test_escape_html_in_list_of_dicts(self):
        labels = [{"name": "<script>alert(1)</script>"}, {"name": "ok"}]
        result = HtmlEscapeUtils.escape_html_in_object(labels)

        self.assertEqual(result[0]["name"], "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertEqual(result[1]["name"], "ok")

    def test_escape_disabled_by_env_var(self):
        """Test that escaping can be disabled via environment variable"""
        os.environ[HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR] = "true"
        
        try:
            text = "Hello <script>alert('test')</script> world"
            result = HtmlEscapeUtils.escape_html_tags(text)
            self.assertEqual(result, text)  # Should be unchanged
            
            test_obj = SampleData()
            result = HtmlEscapeUtils.escape_html_in_object(test_obj)
            self.assertEqual(result.description, "<script>alert('xss')</script>")  # Should be unchanged
        finally:
            # Clean up environment variable
            del os.environ[HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR]

    def test_escape_html_in_dictionary(self):
        """Test HTML escaping in dictionary objects"""
        test_dict = {
            "name": "Test",
            "description": "<script>alert('xss')</script>",
            "tags": ["<tag>", "normal_tag"]
        }
        result = HtmlEscapeUtils.escape_html_in_object(test_dict)
        
        self.assertEqual(result["name"], "Test")
        self.assertEqual(result["description"], "&lt;script&gt;alert('xss')&lt;/script&gt;")
        self.assertEqual(result["tags"][0], "&lt;tag&gt;")
        self.assertEqual(result["tags"][1], "normal_tag")

    def test_escape_openapi_model_parameters(self):
        """OpenAPI models hide fields from dir(); parameters must still be escaped."""
        from adapters_api.models import AutoTestResultsForTestRunModel, TestStatusType

        model = AutoTestResultsForTestRunModel(
            configuration_id="cfg",
            auto_test_external_id="ext",
            status_type=TestStatusType("Succeeded"),
            parameters={"description": '<script>alert("1")</script>'},
            message='<img src=x onerror=alert(1)>',
        )
        HtmlEscapeUtils.escape_html_in_object(model)

        self.assertEqual(
            model.parameters["description"],
            '&lt;script&gt;alert("1")&lt;/script&gt;',
        )
        self.assertEqual(model.message, "&lt;img src=x onerror=alert(1)&gt;")

    def test_client_s_tag_param_and_legacy_entities(self):
        """Plain <s>/<script> params escape to entities; already-escaped text stays stable."""
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags('<s>alert("1")</s>'),
            '&lt;s&gt;alert("1")&lt;/s&gt;',
        )
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags('&lt;script&gt;alert("1")&lt;/script&gt;'),
            '&lt;script&gt;alert("1")&lt;/script&gt;',
        )


class TestHtmlEscapeCornerCases(unittest.TestCase):
    """TMS-40602: corner cases for tag detection vs pytest / traceback noise."""

    def test_empty_and_whitespace(self):
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(""), "")
        self.assertEqual(HtmlEscapeUtils.escape_html_tags("   "), "   ")
        self.assertEqual(HtmlEscapeUtils.escape_html_tags("\n\t"), "\n\t")

    def test_comparisons_and_arrows_unchanged(self):
        cases = [
            "a < b",
            "a > b",
            "a <= b && b >= c",
            "x -> y",
            "x => y",
            ">> redirect",
            "<< shift",
            "1 < 2 < 3",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_pytest_failure_marker_unchanged(self):
        # pytest uses a lone '>' as the failure caret
        text = "E       AssertionError\n>       assert False"
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_python_special_frames_unchanged(self):
        cases = [
            "in <module>",
            "in <lambda>",
            "in <listcomp>",
            "in <genexpr>",
            "in <setcomp>",
            "in <dictcomp>",
            'File "<stdin>", line 1',
            'File "<string>", line 1',
            "File \"<stdin>\", line 1, in <module>",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_python_object_and_function_reprs_unchanged(self):
        cases = [
            "<Foo object at 0x1>",
            "<tests.api.TestFindPerson object at 0x7f7580519b90>",
            "<function foo at 0x7f757e9d0750>",
            "<bound method A.b of <A object at 0x2>>",
            "<class 'str'>",
            "ApiClients(arm=<CftClientExtended object at 0x3>)",
            "operators = Operators(iapi_bk=<CustomerRegistration object at 0x4>)",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_type_hint_arrow_in_fixture_signature(self):
        text = "def bk_user_with_yo(self, api_clients: ApiClients, operators: Operators) -> UserData:"
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_tms40602_fixture_header_sample(self):
        """Reproduce the TMS-40602 report-header dump shape."""
        header = (
            "self = <tests.tests_ru.tests_cft.api.test_find_person.TestFindPerson object at 0x7f7580519b90>\n"
            "api_clients = ApiClients(arm=ArmClients(cft=<core.clients.arm_clients.cft_client.CftClientExtended "
            "object at 0x7f757edec590>), user_factory=<qa_user_factory_operator.user_factory_client."
            "UserFactoryClient object at 0x7f757e9d0750>)\n"
            "operators = Operators(iapi_bk=<qa_bindomer_client.operators.customer_registration_operators."
            "customer_registration_iapi_bk_operator object at 0x7f757e8c87d0>, "
            "fees_operator=<qa_arm_clients.fees_operator.FeesOperator object at 0x7f757e8cb0d0>, "
            "emul_tsoid_operator=None)\n"
            "@pytest.fixture(scope=\"class\")\n"
            "def bk_user_with_yo(self, api_clients: ApiClients, operators: Operators) -> UserData:\n"
            ">       operators.iapi_bk.perform_iapi_user_registration(\n"
        )
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(header), header)
        self.assertNotIn("&lt;", HtmlEscapeUtils.escape_html_tags(header))
        self.assertNotIn("&gt;", HtmlEscapeUtils.escape_html_tags(header))

    def test_self_closing_and_uppercase_tags(self):
        self.assertEqual(HtmlEscapeUtils.escape_html_tags("<BR/>"), "&lt;BR/&gt;")
        self.assertEqual(HtmlEscapeUtils.escape_html_tags("<IMG SRC=x>"), "&lt;IMG SRC=x&gt;")
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags("<Script>alert(1)</Script>"),
            "&lt;Script&gt;alert(1)&lt;/Script&gt;",
        )

    def test_tags_with_double_and_single_quoted_attrs(self):
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags('<a href="https://x.test">'),
            '&lt;a href="https://x.test"&gt;',
        )
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags("<a href='https://x.test'>"),
            "&lt;a href='https://x.test'&gt;",
        )
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags('<img src=x onerror=alert(1)>'),
            '&lt;img src=x onerror=alert(1)&gt;',
        )

    def test_nested_and_multiple_tags(self):
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags("<b><i>x</i></b>"),
            "&lt;b&gt;&lt;i&gt;x&lt;/i&gt;&lt;/b&gt;",
        )
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags("a <b>b</b> c <i>d</i>"),
            "a &lt;b&gt;b&lt;/b&gt; c &lt;i&gt;d&lt;/i&gt;",
        )

    def test_mixed_math_and_html_only_tags_escaped(self):
        text = "value < 10 and <b>bold</b> and value > 1"
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags(text),
            "value < 10 and &lt;b&gt;bold&lt;/b&gt; and value > 1",
        )

    def test_comment_and_doctype_like_forms(self):
        # Leading '!' is not a letter tag name start in our pattern → leave alone
        self.assertEqual(HtmlEscapeUtils.escape_html_tags("<!-- comment -->"), "<!-- comment -->")
        self.assertEqual(
            HtmlEscapeUtils.escape_html_tags("<!DOCTYPE html>"),
            "<!DOCTYPE html>",
        )

    def test_incomplete_and_broken_brackets(self):
        cases = [
            "<",
            ">",
            "<<",
            ">>",
            "<div",
            "div>",
            "</",
            "</>",
            "< div>",
            "<1tag>",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_ampersand_alone_unchanged(self):
        text = "Tom & Jerry &lt;already&gt;"
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_idempotent_when_only_entities(self):
        text = "Already &lt;div&gt; and &lt;/div&gt;"
        self.assertEqual(HtmlEscapeUtils.escape_html_tags(text), text)

    def test_no_escape_env_case_insensitive(self):
        for value in ("TRUE", "True", "true"):
            os.environ[HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR] = value
            try:
                raw = "<script>x</script>"
                self.assertEqual(HtmlEscapeUtils.escape_html_tags(raw), raw)
            finally:
                del os.environ[HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR]

    def test_escape_html_in_object_none_and_empty_list(self):
        self.assertIsNone(HtmlEscapeUtils.escape_html_in_object(None))
        self.assertIsNone(HtmlEscapeUtils.escape_html_in_object_list(None))
        self.assertEqual(HtmlEscapeUtils.escape_html_in_object_list([]), [])

    def test_nested_dict_and_list_escaping(self):
        payload = {
            "outer": {
                "msg": "ok < 1",
                "html": "<span>x</span>",
                "items": ["safe", "<b>y</b>", "<Foo object at 0x9>"],
            }
        }
        result = HtmlEscapeUtils.escape_html_in_object(payload)
        self.assertEqual(result["outer"]["msg"], "ok < 1")
        self.assertEqual(result["outer"]["html"], "&lt;span&gt;x&lt;/span&gt;")
        self.assertEqual(result["outer"]["items"][0], "safe")
        self.assertEqual(result["outer"]["items"][1], "&lt;b&gt;y&lt;/b&gt;")
        self.assertEqual(result["outer"]["items"][2], "<Foo object at 0x9>")

    def test_message_and_traces_path_same_as_escape_html_tags(self):
        """TestResult.set_message/set_traces delegate to escape_html_tags."""
        dump = "self = <Bar object at 0x5>\nin <module>\ndef f() -> T:"
        xss_and_dump = '<img src=x onerror=alert(1)>\n' + dump

        self.assertEqual(HtmlEscapeUtils.escape_html_tags(dump), dump)
        traces = HtmlEscapeUtils.escape_html_tags(xss_and_dump)
        self.assertIn("&lt;img", traces)
        self.assertIn("<Bar object at 0x5>", traces)
        self.assertIn("in <module>", traces)
        self.assertIn("-> T", traces)


if __name__ == '__main__':
    unittest.main()
