"""CMF REST client contract tests."""

import httpx

from spotter_ai.config import CMFQueryConfig
from spotter_ai.providers.cmf import CMFProvider


def test_queries_current_stage_based_cmf_api() -> None:
    """Spotter uses CMF's current REST resources and preserves raw evidence."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path == "/api/pipelines":
            return httpx.Response(200, json=["clio-live"])
        if request.url.path == "/api/pipeline-stages/clio-live":
            return httpx.Response(200, json={"stages": ["agent/tool"]})
        if request.url.path == "/api/executions-by-stage/clio-live":
            return httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "execution_id": 7,
                            "execution_properties": [
                                {"name": "Execution_uuid", "value": "execution-1"},
                                {"name": "clio_status", "value": "ok"},
                            ],
                        }
                    ]
                },
            )
        raise AssertionError(f"unexpected CMF request: {request.url}")

    client = httpx.Client(base_url="http://cmf.test", transport=httpx.MockTransport(handler))
    provider = CMFProvider(CMFQueryConfig("http://cmf.test", "clio-live"), client=client)

    assert provider.list_pipelines(10)["items"] == [{"pipeline": "clio-live"}]
    executions = provider.list_executions(None, None, 10)
    assert executions["items"][0]["execution_id"] == "execution-1"
    assert executions["items"][0]["extensions"]["cmf"]["execution_id"] == 7
    assert any(request.url.path.endswith("executions-by-stage/clio-live") for request in requests)
