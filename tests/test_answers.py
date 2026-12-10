import anthropic
import pytest
from pydantic import ValidationError

from agent_runtime_lab.application.answers import Intent, SupportAnswer

VALID = (
    '{"intent": "order_status", "order_id": "A1001",'
    ' "reply": "It is on its way.", "needs_human": false}'
)


def test_a_valid_answer_parses_into_the_model() -> None:
    answer = SupportAnswer.model_validate_json(VALID)
    assert answer.intent is Intent.ORDER_STATUS
    assert answer.order_id == "A1001"
    assert answer.needs_human is False


def test_an_unknown_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        SupportAnswer.model_validate_json(VALID.replace("}", ', "mood": "happy"}'))


def test_an_empty_reply_is_rejected() -> None:
    with pytest.raises(ValidationError):
        SupportAnswer.model_validate_json(VALID.replace("It is on its way.", ""))


def test_length_limits_are_left_out_of_the_schema_the_model_sees() -> None:
    schema = anthropic.transform_schema(SupportAnswer)
    reply = schema["properties"]["reply"]
    assert "maxLength" not in reply
    assert "minLength" not in reply
    assert schema["additionalProperties"] is False
