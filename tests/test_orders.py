from agent_runtime_lab.domain import OrderStatus, refundable_order_ids


def test_refundable_ids_from_a_mapping_keep_their_order() -> None:
    statuses = {
        "ORD-1": OrderStatus.PAID,
        "ORD-2": OrderStatus.IN_TRANSIT,
        "ORD-3": OrderStatus.DELIVERED,
    }
    assert refundable_order_ids(statuses.items()) == ["ORD-1", "ORD-3"]


def test_refundable_ids_from_a_generator_expression() -> None:
    orders = (
        (f"ORD-{n}", OrderStatus.PAID if n % 2 else OrderStatus.SHIPPED)
        for n in range(1, 5)
    )
    assert refundable_order_ids(orders) == ["ORD-1", "ORD-3"]


def test_refundable_ids_of_nothing_is_an_empty_list() -> None:
    assert refundable_order_ids([]) == []
