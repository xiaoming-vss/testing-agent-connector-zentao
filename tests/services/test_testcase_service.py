import pytest

from app.schemas.zentao.imports import ImportListQuery
from app.schemas.zentao.testcase import TestCaseBatchCreateRequest as BatchCreateCaseRequest
from app.services.zentao import ZentaoTestCaseService


class FakeTestCaseClient:
    def __init__(self) -> None:
        self.payloads: list[dict[str, object]] = []

    async def create_testcase(self, payload: dict[str, object]) -> dict[str, object]:
        self.payloads.append(payload)
        return {"status": "success", "id": 455 + len(self.payloads)}

    async def list_execution_testcases(
        self,
        execution_id: int,
        params: dict[str, str | int],
    ) -> dict[str, object]:
        assert execution_id == 11
        assert params == {"browseType": "all", "recPerPage": 100, "pageID": 1}
        return {
            "status": "success",
            "total": "1",
            "testcases": [{"id": 999, "case": "123"}],
        }

    async def get_testcase(self, case_id: int) -> dict[str, object]:
        assert case_id == 123
        return {
            "status": "success",
            "testcase": {
                "id": "123",
                "module": "Login Module",
                "title": "Login succeeds",
                "precondition": "User is registered",
                "pri": "1",
                "type": "functional",
                "deleted": "0",
                "steps": [
                    {"desc": "Enter account and password", "expect": "Input succeeds"},
                    {"desc": "Click login", "expect": "Login succeeds"},
                ],
            },
        }


@pytest.mark.anyio
async def test_create_testcases_forwards_payloads_and_normalizes_result() -> None:
    testcase_client = FakeTestCaseClient()
    service = ZentaoTestCaseService(testcase_client=testcase_client)

    result = await service.create_testcases(
        BatchCreateCaseRequest(
            productID=1,
            project=2,
            execution=3,
            cases=[
                {
                    "title": "测试压敏模块显示是否正常111223333444",
                    "module": 0,
                    "story": 0,
                    "pri": 3,
                    "precondition": "dddddddddddddddd",
                    "steps": ["步骤1", "步骤2"],
                    "expects": ["期望1", "期望2"],
                },
                {
                    "title": "第二条测试用例",
                    "module": 0,
                    "story": 0,
                    "pri": 3,
                    "precondition": "",
                    "steps": ["步骤A"],
                    "expects": ["期望A"],
                },
            ],
        )
    )

    assert testcase_client.payloads == [
        {
            "productID": 1,
            "title": "测试压敏模块显示是否正常111223333444",
            "module": 0,
            "story": 0,
            "pri": 3,
            "precondition": "dddddddddddddddd",
            "steps": ["步骤1", "步骤2"],
            "expects": ["期望1", "期望2"],
            "stepType": ["step", "step"],
            "project": 2,
            "execution": 3,
        },
        {
            "productID": 1,
            "title": "第二条测试用例",
            "module": 0,
            "story": 0,
            "pri": 3,
            "precondition": "",
            "steps": ["步骤A"],
            "expects": ["期望A"],
            "stepType": ["step"],
            "project": 2,
            "execution": 3,
        },
    ]
    assert result.total == 2
    assert [item.id for item in result.items] == [456, 457]
    assert [item.status for item in result.items] == ["success", "success"]


@pytest.mark.anyio
async def test_list_execution_cases_fetches_case_details_and_normalizes_fields() -> None:
    service = ZentaoTestCaseService(testcase_client=FakeTestCaseClient())

    result = await service.list_execution_cases(11, ImportListQuery())

    assert result.total == 1
    assert result.items[0].id == "123"
    assert result.items[0].module == "Login Module"
    assert result.items[0].title == "Login succeeds"
    assert result.items[0].preconditions == "User is registered"
    assert result.items[0].steps == "1. Enter account and password\n2. Click login"
    assert result.items[0].expectedResults == "1. Input succeeds\n2. Login succeeds"
    assert result.items[0].priority == "P1"
    assert result.items[0].caseType == "functional"
    assert result.items[0].orderNo == 1
    assert result.items[0].deleted is False
