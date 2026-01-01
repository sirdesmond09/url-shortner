from rest_framework import pagination, status
from rest_framework.response import Response


class CustomLimitOffsetPagination(pagination.LimitOffsetPagination):
    def __init__(self, default_limit=20):
        self.default_limit = default_limit

    def get_paginated_response(self, data):

        data = {
            "count": self.count,
            "next": self.get_next_link(),
            "previous": self.get_previous_link(),
            "results": data,
        }

        return Response(data, status=status.HTTP_200_OK)
