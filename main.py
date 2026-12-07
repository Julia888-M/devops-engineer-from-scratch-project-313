import os

import sentry_sdk
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

sentry_dsn = os.getenv("SENTRY_DSN")
if sentry_dsn:
    sentry_sdk.init(
        dsn=sentry_dsn,
    #    send_default_pii=True,
    #    max_request_body_size="always",
        traces_sample_rate=0,
        send_client_reports=False,
        auto_session_tracking=False,
    )

app = FastAPI()


@app.get("/ping", response_class=PlainTextResponse)
def ping():
    return "pong"


@app.get("/sentry-debug")
async def trigger_error():
    return 1 / 0


