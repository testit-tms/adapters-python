import os
import re
import logging
from typing import Any, List, Optional
from datetime import datetime, date, time, timedelta
from decimal import Decimal
from uuid import UUID


class HtmlEscapeUtils:
    """
    HTML escape utilities for preventing XSS attacks.
    Escapes HTML tags in strings and objects using reflection.

    Aligned with adapters-java HtmlEscapeUtils intent: escape real HTML tags
    as &lt;/&gt;. Unlike a blanket replace of every '<'/'>' after a loose match,
    only matched tags are rewritten so pytest dumps like
    ``<Foo object at 0x>``, ``in <module>``, ``->`` stay readable in TMS.
    """

    NO_ESCAPE_HTML_ENV_VAR = "NO_ESCAPE_HTML"

    # Python traceback / repr tokens that look like tags but are not HTML.
    _PY_SPECIAL = (
        "module",
        "lambda",
        "listcomp",
        "genexpr",
        "setcomp",
        "dictcomp",
        "stdin",
        "string",
    )

    # Real HTML tags: <tag>, </tag>, <tag/>, <tag attr="v">.
    # Does not match ``<ClassName object at 0x...>`` (words without '=' after name).
    _HTML_TAG_PATTERN = re.compile(
        r"""</?(?!(?:{special})\b)[a-zA-Z][a-zA-Z0-9:_-]*"""
        r"""(?:\s+[a-zA-Z_:][-a-zA-Z0-9_:.]*(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?)*"""
        r"""\s*/?>""".format(special="|".join(_PY_SPECIAL)),
        re.IGNORECASE,
    )

    @staticmethod
    def escape_html_tags(text: Optional[str]) -> Optional[str]:
        """
        Escapes HTML tags to prevent XSS attacks.
        Only rewrites matched tags to &lt;/&gt; (same entities as Java adapters).
        """
        if text is None:
            return None

        no_escape_html = os.environ.get(HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR, "").lower()
        if no_escape_html == "true":
            return text

        if not HtmlEscapeUtils._HTML_TAG_PATTERN.search(text):
            return text

        def _escape_match(match):
            return match.group(0).replace("<", "&lt;").replace(">", "&gt;")

        return HtmlEscapeUtils._HTML_TAG_PATTERN.sub(_escape_match, text)

    @staticmethod
    def escape_html_in_object(obj: Any) -> Any:
        """
        Escapes HTML tags in all string attributes of an object using reflection.
        Also processes list attributes: if list of objects - calls escape_html_in_object_list,
        if list of strings - escapes each string.
        Can be disabled by setting NO_ESCAPE_HTML environment variable to "true".
        """
        if obj is None:
            return None

        no_escape_html = os.environ.get(HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR, "").lower()
        if no_escape_html == "true":
            return obj

        try:
            if isinstance(obj, list):
                HtmlEscapeUtils._process_list(obj)
            elif isinstance(obj, dict):
                HtmlEscapeUtils._process_dict(obj)
            else:
                HtmlEscapeUtils._process_object_attributes(obj)
        except Exception as e:
            logging.debug(f"Error processing object attributes: {e}")

        return obj

    @staticmethod
    def escape_html_in_object_list(obj_list: Optional[List[Any]]) -> Optional[List[Any]]:
        """
        Escapes HTML tags in list items: strings in-place, objects via reflection.
        Can be disabled by setting NO_ESCAPE_HTML environment variable to "true".
        """
        if obj_list is None:
            return None

        no_escape_html = os.environ.get(HtmlEscapeUtils.NO_ESCAPE_HTML_ENV_VAR, "").lower()
        if no_escape_html == "true":
            return obj_list

        HtmlEscapeUtils._process_list(obj_list)
        return obj_list

    @staticmethod
    def _process_dict(obj: dict) -> None:
        for key, value in obj.items():
            if HtmlEscapeUtils._should_skip_attr(str(key)):
                continue
            if isinstance(value, str):
                obj[key] = HtmlEscapeUtils.escape_html_tags(value)
            elif isinstance(value, list):
                HtmlEscapeUtils._process_list(value)
            elif isinstance(value, dict):
                HtmlEscapeUtils._process_dict(value)
            elif value is not None and not HtmlEscapeUtils._is_simple_type(type(value)):
                HtmlEscapeUtils.escape_html_in_object(value)

    @staticmethod
    def _iter_object_attr_names(obj: Any):
        """
        OpenAPI models store fields in attribute_map/_data_store; they are not listed by dir().
        Prefer those maps, fall back to public dir() attributes for plain objects.
        """
        attribute_map = getattr(obj, "attribute_map", None)
        if isinstance(attribute_map, dict) and attribute_map:
            return attribute_map.keys()

        data_store = getattr(obj, "_data_store", None)
        if isinstance(data_store, dict) and data_store:
            return data_store.keys()

        return (
            attr_name
            for attr_name in dir(obj)
            if not attr_name.startswith("_") and not callable(getattr(obj, attr_name, None))
        )

    @staticmethod
    def _should_skip_attr(attr_name: str) -> bool:
        return (
            attr_name.startswith("_")
            or attr_name.startswith("external_id")
            or attr_name.startswith("externalId")
            or attr_name.startswith("auto_test_external_id")
            or attr_name.startswith("autoTestExternalId")
        )

    @staticmethod
    def _process_object_attributes(obj: Any) -> None:
        for attr_name in HtmlEscapeUtils._iter_object_attr_names(obj):
            if HtmlEscapeUtils._should_skip_attr(attr_name):
                continue

            try:
                value = getattr(obj, attr_name, None)
                if callable(value):
                    continue
                HtmlEscapeUtils._process_attribute_value(obj, attr_name, value)
            except Exception as e:
                logging.debug(f"Error processing attribute {attr_name}: {e}")

    @staticmethod
    def _process_attribute_value(obj: Any, attr_name: str, value: Any) -> None:
        if isinstance(value, str):
            try:
                setattr(obj, attr_name, HtmlEscapeUtils.escape_html_tags(value))
            except AttributeError:
                pass
        elif isinstance(value, list):
            HtmlEscapeUtils._process_list(value)
        elif isinstance(value, dict):
            HtmlEscapeUtils._process_dict(value)
            try:
                setattr(obj, attr_name, value)
            except AttributeError:
                pass
        elif value is not None and not HtmlEscapeUtils._is_simple_type(type(value)):
            HtmlEscapeUtils.escape_html_in_object(value)

    @staticmethod
    def _process_list(lst: List[Any]) -> None:
        if not lst:
            return

        first_element = lst[0]

        if isinstance(first_element, str):
            for i, item in enumerate(lst):
                if isinstance(item, str):
                    lst[i] = HtmlEscapeUtils.escape_html_tags(item)
        elif first_element is not None:
            for item in lst:
                HtmlEscapeUtils.escape_html_in_object(item)

    @staticmethod
    def _is_simple_type(obj_type: type) -> bool:
        simple_types = {
            bool,
            int,
            float,
            complex,
            bytes,
            bytearray,
            str,
            datetime,
            date,
            time,
            timedelta,
            Decimal,
            UUID,
            type(None),
        }

        return obj_type in simple_types or (
            hasattr(obj_type, "__bases__")
            and any(base.__name__ == "Enum" for base in obj_type.__bases__)
        )
