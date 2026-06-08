import asyncio

from app.clients.zentao.testcase_client import ZentaoTestCaseClient
from app.schemas.zentao.imports import (
    ImportListData,
    ImportListQuery,
    extract_total,
)
from app.schemas.zentao.testcase import (
    TestCaseBatchCreateData,
    TestCaseBatchCreateRequest,
    TestCaseCreateData,
    TestCaseImportData,
    extract_case_id,
)


class ZentaoTestCaseService:
    def __init__(
        self,
        testcase_client: ZentaoTestCaseClient,
    ) -> None:
        self._testcase_client = testcase_client

    async def create_testcases(
        self,
        payload: TestCaseBatchCreateRequest,
    ) -> TestCaseBatchCreateData:
        payloads = payload.to_zentao_payloads()
        create_payloads = await asyncio.gather(
            *[self._testcase_client.create_testcase(item) for item in payloads]
        )
        items = (
            [TestCaseCreateData.from_upstream(payload) for payload in create_payloads]
            if create_payloads
            else []
        )
        return TestCaseBatchCreateData(total=len(items), items=items)

    async def list_execution_cases(
        self,
        execution_id: int,
        query: ImportListQuery,
    ) -> ImportListData[TestCaseImportData]:
        testcase_list_payload = await self._testcase_client.list_execution_testcases(
            execution_id,
            params=query.to_zentao_params(),
        )
        case_ids = [
            case_id
            for item in testcase_list_payload.get("testcases", [])
            if isinstance(item, dict)
            for case_id in [extract_case_id(item)]
            if case_id is not None
        ]
        testcase_payloads = await asyncio.gather(
            *[self._testcase_client.get_testcase(case_id) for case_id in case_ids]
        )
        testcases = [
            TestCaseImportData.from_upstream(payload["testcase"], order_no=index)
            for index, payload in enumerate(testcase_payloads, start=1)
        ]
        return ImportListData(
            items=testcases,
            total=extract_total(testcase_list_payload, len(testcases)),
        )
