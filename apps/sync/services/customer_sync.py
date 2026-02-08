from apps.sync.models import Customer
from apps.infrastructure.s3 import S3MediaService


class CustomerService:

    def get_or_create_customer(self, customer_id: str) -> Customer:
        customer = Customer.objects.filter(id=customer_id).first()
        if customer:
            return customer

        data = self._fetch_customer(customer_id)

        avatar_s3_key = None
        if data.get("avatar_url"):
            avatar_s3_key = S3MediaService.save_from_url(data["avatar_url"])

        return Customer.objects.create(
            id=data["id"],
            name=data["name"],
            avatar_url=data.get("avatar_url"),
            avatar_s3_key=avatar_s3_key,
        )

    def _fetch_customer(self, customer_id: str) -> dict:
        """
        Функция полчения данных юзера. Будем считать что может падать
        """
        ...
