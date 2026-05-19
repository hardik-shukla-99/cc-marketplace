from django.contrib import admin
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from strawberry.django.views import GraphQLView

from schema.schema import schema


def health_view(request):
    return JsonResponse({"status": "ok"})


async def health_db_view(request):
    from django.db import connection
    try:
        await connection.ensure_connection()
        return JsonResponse({"status": "ok", "db": "connected"})
    except Exception as exc:
        return JsonResponse({"status": "error", "db": str(exc)}, status=503)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("graphql", csrf_exempt(GraphQLView.as_view(schema=schema))),
    path("health", health_view),
    path("health/db", health_db_view),
]
