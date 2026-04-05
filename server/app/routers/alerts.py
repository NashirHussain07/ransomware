from fastapi import APIRouter, Depends

from server.app.dependencies import get_alert_store

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
def list_alerts(store=Depends(get_alert_store)):
    return store.list_alerts()
