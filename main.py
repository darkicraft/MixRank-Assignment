from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

from backend import service
from backend.models import ExampleResponse, MatrixResponse, SdkResponse, SdkRow

app = FastAPI()
app.frontend("/", directory="frontend")


def _check_sdks(sdk_ids: list[int]):
    sdk_ids = list(dict.fromkeys(sdk_ids))  # removes duplicates, keeps order
    if len(sdk_ids) > 8:
        raise HTTPException(status_code=400, detail="Max 8 SDKs allowed")

    names = dict(service.get_sdks(sdk_ids))
    if len(names) < len(sdk_ids):
        raise HTTPException(status_code=400, detail="Unknown SDK id")

    return sdk_ids, names


@app.get("/sdks")
def get_sdks(sdk: Annotated[list[int] | None, Query()] = None) -> SdkResponse:
    if sdk is None:
        rows = service.get_sdks()
    else:
        sdk = list(dict.fromkeys(sdk))
        rows = service.get_sdks(sdk)
        if len(rows) < len(sdk):
            raise HTTPException(status_code=400, detail="Unknown SDK id")
    return SdkResponse(sdks=[SdkRow(id=id, label=label) for id, label in rows])


@app.get("/matrix")
def get_matrix(sdk: Annotated[list[int], Query()]) -> MatrixResponse:
    sdk, names = _check_sdks(sdk)
    labels = [names[id] for id in sdk] + ["Not in selection"]
    values = service.get_matrix(sdk)
    return MatrixResponse(labels=labels, values=values)


@app.get("/examples")
def get_examples(
    sdk: Annotated[list[int], Query()],
    from_sdk: Annotated[int | None, Query(alias="from")] = None,
    to_sdk: Annotated[int | None, Query(alias="to")] = None,
) -> ExampleResponse:
    sdk, _ = _check_sdks(sdk)

    if from_sdk is not None and from_sdk not in sdk:
        raise HTTPException(status_code=400, detail="'from' must be in 'sdk'")

    if to_sdk is not None and to_sdk not in sdk:
        raise HTTPException(status_code=400, detail="'to' must be in 'sdk'")

    app_ids = service.get_examples(sdk, from_sdk, to_sdk)
    app_labels = [name for _, name in service.get_apps(app_ids)]
    return ExampleResponse(labels=app_labels)
