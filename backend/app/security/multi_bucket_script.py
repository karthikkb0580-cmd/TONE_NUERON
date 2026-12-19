MULTI_BUCKET_SCRIPT = """
local count = #KEYS
local minimum_ttl = tonumber(ARGV[1])

local server_time = redis.call("TIME")

local now =
    tonumber(server_time[1]) +
    tonumber(server_time[2]) / 1000000

local states = {}
local allowed = 1
local maximum_retry = 0

for i = 1, count do
    local offset = 2 + (i - 1) * 3

    local capacity = tonumber(ARGV[offset])
    local refill_rate = tonumber(ARGV[offset + 1])
    local cost = tonumber(ARGV[offset + 2])

    local state = redis.call(
        "HMGET",
        KEYS[i],
        "tokens",
        "updated_at"
    )

    local tokens = tonumber(state[1])
    local updated_at = tonumber(state[2])

    if tokens == nil then
        tokens = capacity
    end

    if updated_at == nil then
        updated_at = now
    end

    local effective_now = math.max(now, updated_at)

    local elapsed = effective_now - updated_at

    tokens = math.min(
        capacity,
        tokens + elapsed * refill_rate
    )

    local retry_after = 0

    if tokens < cost then
        allowed = 0

        retry_after = math.ceil(
            (cost - tokens) / refill_rate
        )

        maximum_retry = math.max(
            maximum_retry,
            retry_after
        )
    end

    local ttl = math.max(
        minimum_ttl,
        math.ceil(capacity / refill_rate)
        + math.ceil(effective_now - now)
    )

    states[i] = {
        tokens = tokens,
        updated_at = effective_now,
        cost = cost,
        ttl = ttl,
        retry_after = retry_after
    }
end

local response = {
    allowed,
    maximum_retry
}

for i = 1, count do
    local state = states[i]

    if allowed == 1 then
        state.tokens = state.tokens - state.cost

        redis.call(
            "HSET",
            KEYS[i],
            "tokens",
            tostring(state.tokens),
            "updated_at",
            tostring(state.updated_at)
        )

        redis.call(
            "EXPIRE",
            KEYS[i],
            state.ttl
        )
    end

    table.insert(
        response,
        tostring(state.tokens)
    )

    table.insert(
        response,
        state.retry_after
    )
end

return response
"""
