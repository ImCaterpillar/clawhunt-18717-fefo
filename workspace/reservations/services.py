from rest_framework.exceptions import APIException
class NotImplementedReservation(APIException):
    status_code = 501
    default_detail = "reservation feature is intentionally unfinished in the starter workspace"
    default_code = "not_implemented"
def fingerprint(tenant_id, sku_id, quantity):
    return ""
def _payload(reservation):
    return {}
def create_reservation(*, tenant_id, sku_id, quantity, idempotency_key):
    raise NotImplementedReservation()
def release_reservation(reservation, quantity=None):
    raise NotImplementedReservation()
def fulfill_reservation(reservation, quantity=None):
    raise NotImplementedReservation()
