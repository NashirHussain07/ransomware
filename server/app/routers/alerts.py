from fastapi import APIRouter, Depends

from server.app.dependencies import get_alert_store, verify_dashboard_token

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
def list_alerts(_=Depends(verify_dashboard_token), store=Depends(get_alert_store)):
    return store.list_alerts()
