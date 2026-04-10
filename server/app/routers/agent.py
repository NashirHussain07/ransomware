import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from server.app.config import settings
from server.app.dependencies import get_alert_store, get_containment_service, get_inference_service, verify_api_token
from server.app.schemas import AgentHeartbeat, AlertRecord, DetectionRequest

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/heartbeat")
def heartbeat(payload: AgentHeartbeat, _=Depends(verify_api_token)):
    return {
        "status": "received",
        "agent_id": payload.agent_id,
        "events": len(payload.events),
        "trap_events": len(payload.trap_events),
    }


@router.post("/detect")
def detect(
    payload: DetectionRequest,
    _=Depends(verify_api_token),
    inference=Depends(get_inference_service),
    store=Depends(get_alert_store),
    containment=Depends(get_containment_service),
):
    result = inference.detect(payload)

    if result.is_ransomware:
        message = f"Possible ransomware activity on host {payload.host}"
        alert = AlertRecord(
            id=str(uuid.uuid4()),
            level="critical",
            message=message,
            result=result,
            created_at=datetime.now(timezone.utc),
        )
        if settings.enable_containment:
            process_names = list(result.suspected_processes) or [e.process_name for e in payload.events if e.process_name]
            contained, notes = containment.terminate_suspect_processes(process_names)
            alert.contained = contained
            alert.containment_notes = notes
        store.append_alert(alert)

    return result
