from fastapi.responses import JSONResponse


def success(data):
    return {
        "ok": True,
        "data": data
    }


def error(code: str, message: str, status_code: int):
    return JSONResponse(
        status_code=status_code,
        content={
            "ok": False,
            "error": {
                "code": code,
                "message": message
            }
        },
    )