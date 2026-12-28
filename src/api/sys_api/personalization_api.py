"""Manage the signed-in user's agent preferences."""
import logging

from fastapi import APIRouter, HTTPException, Query

from src.api.security import AuthorizedRoute, bind_user_id
from src.common import personalization


router = APIRouter(route_class=AuthorizedRoute)
_LOG = logging.getLogger(__name__)


class SaveRequest(personalization.PersonalizationEdit):
    user_id: str = ""


def _account_action(function, user_id, *args):
    user = bind_user_id(user_id, self_only=True)
    try:
        return function(user, *args)
    except personalization.PersonalizationConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except Exception as exc:
        _LOG.warning("Personalization storage unavailable (%s)", type(exc).__name__)
        raise HTTPException(503, "Personalization temporarily unavailable") from exc


@router.get("/personalization")
def read(user_id: str = "") -> personalization.UserPersonalization:
    return _account_action(personalization.get_profile, user_id)


@router.put("/personalization")
def save(request: SaveRequest) -> personalization.UserPersonalization:
    return _account_action(personalization.save_profile, request.user_id, request)


@router.delete("/personalization")
def clear(revision: str = Query(max_length=32), user_id: str = "") -> personalization.UserPersonalization:
    return _account_action(personalization.clear_profile, user_id, revision)


@router.delete("/personalization/suggestions")
def dismiss(revision: str = Query(max_length=32), user_id: str = "") -> personalization.UserPersonalization:
    return _account_action(personalization.dismiss_suggestions, user_id, revision)


@router.delete("/personalization/learned")
def reset_learning(revision: str = Query(max_length=32), user_id: str = "") -> personalization.UserPersonalization:
    return _account_action(personalization.clear_learning, user_id, revision)
