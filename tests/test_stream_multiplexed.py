"""Subscriptions on the multiplexed stream."""

import asyncio
import datetime as dt

import pytest

from conftest import FAST, within
from therundown import (
    InvalidArgumentError,
    ReconnectOptions,
    StreamActionError,
    StreamClosedError,
)
from therundown.stream import ResumeFailure, StreamGap, SubscribedFrame, _engine, _streams
from therundown.stream._streams import CHANNELS, wire_params


def open_mux(server, **options):
    return server.open("multiplexed", **options)


async def subscribe(stream, conn, channel, **params):
    """Subscribes and lets the server accept. Gives the subscription and what the client sent."""
    subscribing = asyncio.ensure_future(stream.subscribe(channel, **params))
    sent = await conn.next()
    await conn.send({"type": "subscribed", "id": sent["id"]})
    return await within(subscribing), sent


async def deliver(stream, conn, *frames):
    """Sends frames and waits until the reader has them."""
    await conn.send(*frames)
    for frame in frames:
        assert (await within(stream.__anext__())).type == frame["type"]


async def sent_nothing(stream, conn):
    await stream.request_usage()
    assert await conn.next() == {"action": "usage"}


def delta(id, sub_sequence, kind="market_price", **data):
    data = {"meta": {"type": kind}, "data": data}
    return {"type": "delta", "id": id, "sub_sequence": sub_sequence, "data": data}


async def read_through(stream, conn):
    """Reads up to a frame sent now, so that every callback queued before it has run."""
    await conn.send(delta("marker", 1))
    while getattr(await within(stream.__anext__()), "id", None) != "marker":
        pass


def details(error):
    """Everything an error tells the caller."""
    return type(error), str(error), getattr(error, "code", None), getattr(error, "id", None)


async def test_subscribe(server):
    stream, conn, _ = await open_mux(server)
    ids = [f"{channel}-{n}" for n, channel in enumerate(CHANNELS, 1)]
    for id, channel in zip(ids, CHANNELS):
        subscription, sent = await subscribe(stream, conn, channel)
        assert sent == {"action": "subscribe", "id": id, "channel": channel, "params": {}}
        assert repr(subscription) == f"AsyncSubscription(id={id!r}, channel={channel!r})"
        # The reader gets the server's answer too.
        frame = await within(stream.__anext__())
        assert isinstance(frame, SubscribedFrame) and frame.id == id
    # An id that is taken is not made up again.
    await subscribe(stream, conn, "scores", id="scores-7")
    await subscribe(stream, conn, "scores")
    ids += ["scores-7", "scores-8"]
    assert stream.subscription_ids == ids

    for channel, params, message in (
        ("weather", {}, "channel must be one of markets, scores, plays, stats, live, futures"),
        ("live", {"id": ""}, "id must be a non-empty string"),
        ("live", {"id": 5}, "id must be a non-empty string"),
        ("live", {"bogus": 1}, "unknown subscription parameter 'bogus'"),
    ):
        with pytest.raises(InvalidArgumentError) as invalid:
            await stream.subscribe(channel, **params)
        assert str(invalid.value) == message
    with pytest.raises(StreamActionError) as taken:
        await stream.subscribe("live", id="live-5")
    message = 'A subscription with id "live-5" already exists'
    assert details(taken.value) == (StreamActionError, message, "duplicate_id", "live-5")
    await sent_nothing(stream, conn)
    assert stream.subscription_ids == ids
    await stream.close()
    assert stream.subscription_ids == []


def test_parameters_as_the_api_reads_them():
    as_sent = {
        "sport_ids": [4, 2],
        "main_line": True,
        "include_live": False,
        "participant_type": "TYPE_TEAM",
        "limit": 0,
        "resume": {"plays": {"a": 3}},
    }
    assert wire_params(as_sent) == as_sent
    assert wire_params(
        {
            "market_ids": (1, 2),
            "affiliate_ids": {19},
            "date": dt.date(2026, 12, 6),
            "offset": 300,
            "event_status": None,
        }
    ) == {"market_ids": [1, 2], "affiliate_ids": [19], "date": "2026-12-06", "offset": "300"}
    for params, message in (
        ({"bogus": 1}, "unknown subscription parameter 'bogus'"),
        ({"sport_ids": "4"}, "sport_ids must be a list"),
        ({"event_ids": b"e1"}, "event_ids must be a list"),
        ({"market_ids": 1}, "market_ids must be a list"),
        ({"resume": {"nope": {}}}, 'resume must look like {"plays": {event_id: sequence}}'),
        ({"resume": 5}, 'resume must look like {"plays": {event_id: sequence}}'),
    ):
        with pytest.raises(InvalidArgumentError) as raised:
            wire_params(params)
        assert str(raised.value) == message


QUOTA = "quota_exceeded:do_not_reconnect_until_reset"
ENDED = (StreamClosedError, f"The stream closed with code 1008 ({QUOTA}) and will not reconnect")


# Every way a subscribe that waits for its answer can fail.
@pytest.mark.parametrize(
    "cause, want, taken_back",
    [
        (
            lambda stream, conn: conn.send(
                {"type": "error", "id": "a", "code": "forbidden", "message": "plan lacks channel"}
            ),
            (StreamActionError, "plan lacks channel", "forbidden", "a"),
            False,
        ),
        (
            lambda stream, conn: conn.send({"type": "error", "id": "a"}),
            (StreamActionError, "The subscription was refused", None, "a"),
            False,
        ),
        (
            None,
            (
                StreamActionError,
                "The server did not answer the subscribe within 0.05 seconds",
                None,
                "a",
            ),
            True,
        ),
        (
            lambda stream, conn: stream.unsubscribe("a"),
            (StreamActionError, "The subscription was cancelled", None, "a"),
            True,
        ),
        (
            lambda stream, conn: stream.close(),
            (StreamActionError, "The stream was closed", None, "a"),
            False,
        ),
        (lambda stream, conn: conn.ws.close(1008, QUOTA), (*ENDED, 1008, None), False),
    ],
    ids=["refused", "refused without a message", "not answered", "unsubscribed", "closed", "ended"],
)
async def test_a_subscribe_that_fails(server, monkeypatch, cause, want, taken_back):
    stream, conn, _ = await open_mux(server)
    if cause is None:
        monkeypatch.setattr(_streams, "ACK_TIMEOUT", 0.05)
    subscribing = asyncio.ensure_future(stream.subscribe("markets", id="a"))
    await conn.next()
    if cause is not None:
        await cause(stream, conn)
    with pytest.raises(Exception) as raised:
        await within(subscribing)
    assert details(raised.value) == want
    assert stream.subscription_ids == []
    if taken_back:
        assert await conn.next() == {"action": "unsubscribe", "id": "a"}
    if stream.state == "closed":
        after = (
            want
            if want[0] is StreamClosedError
            else (StreamActionError, "The stream is closed", None, None)
        )
        with pytest.raises(Exception) as raised:
            await stream.subscribe("markets")
        assert details(raised.value) == after


async def test_a_subscribe_that_is_cancelled_is_taken_back(server):
    stream, conn, _ = await open_mux(server)
    subscribing = asyncio.ensure_future(stream.subscribe("markets", id="a"))
    await conn.next()
    subscribing.cancel()
    with pytest.raises(asyncio.CancelledError):
        await subscribing
    assert await conn.next() == {"action": "unsubscribe", "id": "a"}
    assert stream.subscription_ids == []


async def test_frames_about_a_subscription(server):
    stream, conn, _ = await open_mux(server)
    for id in ("a", "b"):
        await subscribe(stream, conn, "markets", id=id)
        await within(stream.__anext__())
    # An error does not end a subscription that the server has accepted. An unsubscribed does.
    await deliver(stream, conn, {"type": "error", "id": "a", "code": "buffer_overflow"})
    assert stream.subscription_ids == ["a", "b"]
    await deliver(stream, conn, {"type": "unsubscribed", "id": "a"})
    assert stream.subscription_ids == ["b"]
    # A late frame for a subscription that is gone is delivered and changes nothing.
    await deliver(
        stream,
        conn,
        {"type": "subscribed", "id": "a"},
        {"type": "resume_complete", "id": "a", "cursors": {"e1": 1}},
        {"type": "error", "id": "a"},
        {"type": "unsubscribed", "id": "a"},
        delta("a", 1, "play"),
    )
    assert stream.subscription_ids == ["b"]

    for _ in range(2):
        await stream.unsubscribe("b")
    assert await conn.next() == {"action": "unsubscribe", "id": "b"}
    assert stream.subscription_ids == []
    await sent_nothing(stream, conn)


async def test_actions(server):
    stream, conn, _ = await open_mux(server)
    subscription, _ = await subscribe(stream, conn, "markets", id="a")
    day = {"date": dt.date(2026, 12, 6)}
    for action, want in (
        (stream.snapshot("a"), {"action": "snapshot", "id": "a"}),
        (
            stream.resync("a", **day),
            {"action": "resync", "id": "a", "params": {"date": "2026-12-06"}},
        ),
        (subscription.snapshot(limit=3), {"action": "snapshot", "id": "a", "params": {"limit": 3}}),
        (subscription.resync(), {"action": "resync", "id": "a"}),
        (stream.request_usage(), {"action": "usage"}),
        (subscription.unsubscribe(), {"action": "unsubscribe", "id": "a"}),
    ):
        await action
        assert await conn.next() == want
    with pytest.raises(StreamActionError) as raised:
        await stream.snapshot("a")
    message = 'There is no subscription with id "a"'
    assert details(raised.value) == (StreamActionError, message, "not_found", "a")
    await sent_nothing(stream, conn)


async def test_a_reconnect_subscribes_again(server):
    stream, conn, _ = await open_mux(server, reconnect=ReconnectOptions(0.2, 0.2))
    _, first = await subscribe(stream, conn, "markets", id="a", sport_ids=[4], snapshot=True)
    gone, _ = await subscribe(stream, conn, "scores", id="b")
    _, third = await subscribe(stream, conn, "futures", id="c")
    conn.ws.transport.abort()
    while stream.state == "open":
        await asyncio.sleep(0.001)

    # Nothing can be sent now. What changes meanwhile counts for the next connection.
    for action, id in ((stream.snapshot("a"), "a"), (stream.request_usage(), None)):
        with pytest.raises(StreamActionError) as raised:
            await action
        assert details(raised.value) == (StreamActionError, "The stream is not connected", None, id)
    await gone.unsubscribe()
    subscribing = asyncio.ensure_future(stream.subscribe("live", id="d"))

    conn = await server.next()
    assert [await conn.next() for _ in range(3)] == [
        first,
        third,
        {"action": "subscribe", "id": "d", "channel": "live", "params": {}},
    ]
    # The answer for a subscription that had one before is nothing new.
    await conn.send({"type": "subscribed", "id": "a"}, {"type": "subscribed", "id": "d"})
    assert (await within(subscribing)).id == "d"
    assert stream.subscription_ids == ["a", "c", "d"]
    await sent_nothing(stream, conn)


async def test_plays_resume_after_a_reconnect(server):
    stream, conn, _ = await open_mux(server)
    events = {"event_ids": ["e1", "e2"], "limit": 50}
    _, as_before = await subscribe(
        stream, conn, "plays", id="a", **events, snapshot=True, before_sequence=90, after_sequence=3
    )

    def play(event, sequence):
        return delta("a", 1, "play", event_id=event, sequence=sequence)

    def resume(**plays):
        return {**as_before, "params": {**events, "resume": {"plays": plays}}}

    for frames, want in (
        # A resume needs a position for every event.
        ([play("e1", 12)], as_before),
        # A position only moves forward.
        ([play("e2", 1), play("e1", 15), play("e1", 13)], resume(e1=15, e2=1)),
        (
            [{"type": "resume_complete", "id": "a", "cursors": {"e1": 30, "e2": 0}}],
            resume(e1=30, e2=1),
        ),
    ):
        await conn.send(*frames)
        await conn.ws.close(1001)
        conn = await server.next()
        assert await conn.next() == want


async def test_positions_that_make_no_sense_are_ignored(server):
    # The first use of a stream connects it, also when that is a subscribe.
    stream = server.client().stream.multiplexed(reconnect=FAST)
    server.streams.append(stream)
    subscribing = asyncio.ensure_future(stream.subscribe("plays", id="a", event_ids=["e1"]))
    conn = await server.next()
    sent = await conn.next()
    await conn.send({"type": "subscribed", "id": "a"})
    await within(subscribing)
    await conn.send(
        *(delta("a", n, "play", event_id="e1", sequence=n) for n in (None, "5", True, 1.5)),
        *({"type": "resume_complete", "id": "a", "cursors": {"e1": n}} for n in ("5", True, 0)),
        *({"type": "resume_complete", "id": "a", "cursors": cursors} for cursors in (None, ["e1"])),
        delta("a", 0, "play", event_id="e1", sequence=-1),
        delta("a", 0, "play", event_id=["e1"], sequence=3),
        {**delta("a", 0), "data": {"meta": {"type": "play"}, "data": None}},
        {"type": "subscribed", "id": ["a"]},
    )
    await conn.ws.close(1001)
    assert await (await server.next()).next() == sent


async def test_which_subscriptions_resume(server):
    stream, conn, _ = await open_mux(server)
    events = [f"e{n}" for n in range(257)]
    given = {"plays": {"e0": 3}}
    cases = [
        ("plays", {"event_ids": events[:1]}, {"e0": 7}),
        ("plays", {"event_ids": events[:1], "resume": given}, {"e0": 7}),
        # Without event_ids, the events of the resume are the subscription's.
        ("plays", {"resume": given}, {"e0": 7}),
        # The most events a resume can have, and one more.
        ("plays", {"event_ids": events[:256]}, dict.fromkeys(events[:256], 7)),
        ("plays", {"event_ids": events}, None),
        ("plays", {"sport_ids": [4]}, None),
        ("live", {"event_ids": events[:1]}, None),
    ]
    for channel, params, _ in cases:
        subscription, sent = await subscribe(stream, conn, channel, **params)
        assert sent["params"] == params
        cursors = dict.fromkeys(events, 7)
        await conn.send({"type": "resume_complete", "id": subscription.id, "cursors": cursors})
    await conn.ws.close(1001)
    conn = await server.next()
    for _, params, plays in cases:
        want = params if plays is None else {**params, "resume": {"plays": plays}}
        assert (await conn.next())["params"] == want


FAILED = "resume_failed:reconnect_and_retry"


async def test_a_replay_the_server_cannot_send_is_given_up_after_two_tries(server, monkeypatch):
    # Every connection counts as healthy, which starts the backoff again. The failures still count.
    monkeypatch.setattr(_engine, "STABLE_AFTER", 0.0)
    failures = []
    stream, conn, _ = await open_mux(server, on_resume_failed=failures.append)
    _, markets = await subscribe(stream, conn, "markets", id="m", snapshot=True)
    _, plays = await subscribe(stream, conn, "plays", id="p", event_ids=["e1"], snapshot=True)
    await conn.send(delta("p", 1, "play", event_id="e1", sequence=12))
    await conn.ws.close(1001)
    resumed = {**plays, "params": {"event_ids": ["e1"], "resume": {"plays": {"e1": 12}}}}
    for _ in range(2):
        conn = await server.next()
        # The other subscriptions come back each time.
        assert [await conn.next(), await conn.next()] == [markets, resumed]
        await conn.ws.close(1000, FAILED)
    # It subscribes as at first, and reports the failure once that subscription is live.
    conn = await server.next()
    assert [await conn.next(), await conn.next()] == [markets, plays]
    await read_through(stream, conn)
    assert failures == []
    await conn.send({"type": "subscribed", "id": "p"})
    await read_through(stream, conn)
    assert failures == [ResumeFailure("p", {"e1": 12})]
    # A later reconnect asks for no replay and reports nothing more.
    await conn.ws.close(1001)
    conn = await server.next()
    assert [await conn.next(), await conn.next()] == [markets, plays]
    await conn.send({"type": "subscribed", "id": "p"})
    await read_through(stream, conn)
    assert len(failures) == 1


async def test_a_resume_you_passed_is_given_up_the_same_way(server):
    failures = []
    stream, conn, _ = await open_mux(server, on_resume_failed=failures.append)
    resume = {"plays": {"e1": 5, "e2": 9}}
    _, sent = await subscribe(stream, conn, "plays", id="p", limit=50, resume=resume)
    await conn.ws.close(1000, FAILED)
    conn = await server.next()
    assert await conn.next() == sent
    await conn.ws.close(1000, FAILED)
    conn = await server.next()
    # Its events stay the filter.
    assert await conn.next() == {**sent, "params": {"limit": 50, "event_ids": ["e1", "e2"]}}
    await read_through(stream, conn)
    assert failures == []
    await conn.send({"type": "subscribed", "id": "p"})
    await read_through(stream, conn)
    assert failures == [ResumeFailure("p", {"e1": 5, "e2": 9})]


async def test_only_replays_under_way_count(server, monkeypatch):
    # Every connection counts as healthy, as one open for more than five seconds does.
    monkeypatch.setattr(_engine, "STABLE_AFTER", 0.0)
    failures = []
    stream, conn, _ = await open_mux(server, on_resume_failed=failures.append)
    _, a = await subscribe(stream, conn, "plays", id="a", event_ids=["e1"])
    _, b = await subscribe(stream, conn, "plays", id="b", event_ids=["e2"])
    await conn.send(
        delta("a", 1, "play", event_id="e1", sequence=3),
        delta("b", 1, "play", event_id="e2", sequence=4),
    )
    await conn.ws.close(1001)

    def resume(sent, **plays):
        return {**sent, "params": {**sent["params"], "resume": {"plays": plays}}}

    a_resumes, b_resumes = resume(a, e1=3), resume(b, e2=4)
    accepted = [{"type": "subscribed", "id": "a"}, {"type": "subscribed", "id": "b"}]
    # What the stream sends on each connection, and whose replay completes before the failure.
    for want, completed in (
        ([a_resumes, b_resumes], []),
        ([a_resumes, b_resumes], ["a"]),
        # b failed twice in a row and is given up; a failed once since its replay completed.
        ([a_resumes, b], []),
        ([a_resumes, b], []),
    ):
        conn = await server.next()
        assert [await conn.next(), await conn.next()] == want
        replayed = [{"type": "resume_complete", "id": id, "cursors": {}} for id in completed]
        await conn.send(*accepted, *replayed)
        await conn.ws.close(1000, FAILED)
    # a has now failed twice in a row too.
    conn = await server.next()
    assert [await conn.next(), await conn.next()] == [a, b]
    await conn.send(*accepted)
    await read_through(stream, conn)
    assert failures == [ResumeFailure("b", {"e2": 4}), ResumeFailure("a", {"e1": 3})]


async def test_a_replay_counts_as_failed_however_the_connection_ends(server):
    failures = []
    stream, conn, _ = await open_mux(server, on_resume_failed=failures.append)
    _, sent = await subscribe(stream, conn, "plays", id="p", resume={"plays": {"e1": 5}})
    resumed = {**sent, "params": {"resume": {"plays": {"e1": 7}}}}

    async def lifetime_ends():
        await conn.ws.close(1000, "max_lifetime:reconnect_normally")

    async def server_drains():
        await conn.ws.close(1001, "server_draining")

    async def server_shuts_down():
        await conn.ws.close(1001, "server_shutdown:retry_with_backoff")

    async def refused_then_drop():
        # The attempt after it is refused, and that does not count a second time.
        server.refusals.append((503, {}, {}))
        conn.ws.transport.abort()

    async def progress_then_drop():
        await conn.send(delta("p", 1, "play", event_id="e1", sequence=7))
        await read_through(stream, conn)
        conn.ws.transport.abort()

    async def drop():
        conn.ws.transport.abort()

    # Each step ends the connection, then checks what the next one sends.
    for end, want in (
        # Closes the server plans do not count.
        (lifetime_ends, sent),
        (server_drains, sent),
        (server_shuts_down, sent),
        # A connection that ends with no reason counts, because the reason can be lost.
        (refused_then_drop, sent),
        # A replayed play is progress, so the count starts again from the new position.
        (progress_then_drop, resumed),
        (drop, resumed),
    ):
        await end()
        conn = await server.next()
        assert await conn.next() == want
    await read_through(stream, conn)
    assert failures == []
    # A second end in a row with no progress gives the replay up.
    conn.ws.transport.abort()
    conn = await server.next()
    assert await conn.next() == {**sent, "params": {"event_ids": ["e1"]}}
    await conn.send({"type": "subscribed", "id": "p"})
    await read_through(stream, conn)
    assert failures == [ResumeFailure("p", {"e1": 7})]
    # Eight connections and the refused attempt.
    assert len(server.requests) == 9


async def test_a_replay_cut_short_resumes_from_the_newer_position_of_each_event(server):
    failures = []
    stream, conn, _ = await open_mux(server, on_resume_failed=failures.append)
    _, sent = await subscribe(stream, conn, "plays", id="p", resume={"plays": {"a": 7, "b": 11}})
    # The replay delivers a play of a, then the connection ends before b and resume_complete.
    await conn.send(delta("p", 1, "play", event_id="a", sequence=8))
    await read_through(stream, conn)
    conn.ws.transport.abort()
    # That was progress. Then two ends in a row without a new play give the replay up.
    resumed = {**sent, "params": {"resume": {"plays": {"a": 8, "b": 11}}}}
    for _ in range(2):
        conn = await server.next()
        assert await conn.next() == resumed
        conn.ws.transport.abort()
    conn = await server.next()
    assert await conn.next() == {**sent, "params": {"event_ids": ["a", "b"]}}
    await conn.send({"type": "subscribed", "id": "p"})
    await read_through(stream, conn)
    assert failures == [ResumeFailure("p", {"a": 8, "b": 11})]


async def test_gaps_are_reported(server):
    log = []

    async def on_gap(gap):
        log.append(gap)
        # The callback may use the stream.
        await stream.resync(gap.id)

    stream, conn, _ = await open_mux(server, on_gap=on_gap)
    sent = [(await subscribe(stream, conn, "scores", id=id))[1] for id in ("a", "b")]
    # The count may start anywhere, and each subscription has its own.
    await conn.send(*(delta(*at) for at in (("a", 7), ("a", 8), ("b", 1), ("a", 10), ("a", 11))))
    await conn.send(delta("b", 3), delta("b", 4))
    # A new connection counts from 1 again, which is not a gap.
    await conn.ws.close(1001)
    conn = await server.next()
    assert [await conn.next() for _ in range(2)] == sent
    await conn.send(delta("a", 1), delta("a", 3))
    async for frame in stream:
        if frame.type == "delta":
            log.append((frame.id, frame.sub_sequence))
            if len(log) == 12:
                break
    # A gap is reported just before the delta that shows it.
    assert log == [
        ("a", 7),
        ("a", 8),
        ("b", 1),
        StreamGap("a", 9, 10),
        ("a", 10),
        ("a", 11),
        StreamGap("b", 2, 3),
        ("b", 3),
        ("b", 4),
        ("a", 1),
        StreamGap("a", 2, 3),
        ("a", 3),
    ]
    assert [(await conn.next())["id"] for _ in range(3)] == ["a", "b", "a"]


async def test_a_resync_hint_is_delivered_and_is_not_a_gap(server):
    gaps = []
    stream, conn, _ = await open_mux(server, on_gap=gaps.append)
    await subscribe(stream, conn, "markets", id="nba-markets")
    hint = {
        "type": "resync_hint",
        "id": "nba-markets",
        "code": "history_tail_gap",
        "message": "history tail dropped rows (queue_overflow); send resync or fetch REST snapshot/delta to catch up",
        "sequence": 812,
    }
    envelope = {
        "meta": {"type": "resync_hint", "version": "v2"},
        "data": {"code": "history_tail_gap", "reason": "queue_overflow", "message": "m"},
    }
    await conn.send(
        delta("nba-markets", 1),
        delta("nba-markets", 2),
        hint,
        envelope,
        {**hint, "cursor": "42"},
        delta("nba-markets", 3),
    )
    frames = [await within(stream.__anext__()) for _ in range(7)][1:]
    assert [type(frame).__name__ for frame in frames] == [
        "MarketPriceDelta",
        "MarketPriceDelta",
        "ResyncHintFrame",
        "ResyncHintMessage",
        "ResyncHintFrame",
        "MarketPriceDelta",
    ]
    first = frames[2]
    assert (first.id, first.code, first.message, first.sequence) == (
        "nba-markets",
        "history_tail_gap",
        hint["message"],
        812,
    )
    assert frames[3].data.reason == "queue_overflow"
    assert frames[4].model_extra == {"cursor": "42"}
    assert gaps == []
    # The hint changes nothing the stream sends or remembers.
    await sent_nothing(stream, conn)
    assert stream.last_delta_id is None


async def test_the_last_delta_id(server):
    stream, conn, _ = await open_mux(server)
    assert stream.last_delta_id is None
    for position, want in (("100", "100"), ("", "100"), (None, "100"), ("101", "101")):
        await deliver(stream, conn, {"type": "snapshot_complete", "delta_last_id": position})
        assert stream.last_delta_id == want
