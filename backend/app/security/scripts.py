TOKEN_BUCKET_SCRIPT = """
local key = KEYS[1]

local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local cost = tonumber(ARGV[3])
local minimum_ttl = tonumber(ARGV[4])

local server_time = redis.call("TIME")

local now =
    tonumber(server_time[1]) +
    tonumber(server_time[2]) / 1000000

local state = redis.call(
    "HMGET",
    key,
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

local allowed = 0
local retry_after = 0

if tokens >= cost then
    tokens = tokens - cost
    allowed = 1
else
    retry_after = math.ceil(
        (cost - tokens) / refill_rate
    )
end

local refill_time = math.ceil(
    capacity / refill_rate
)

local ttl = math.max(
    minimum_ttl,
    refill_time + math.ceil(effective_now - now)
)

redis.call(
    "HSET",
    key,
    "tokens",
    tostring(tokens),
    "updated_at",
    tostring(effective_now)
)

redis.call(
    "EXPIRE",
    key,
    ttl
)

return {
    allowed,
    tostring(tokens),
    retry_after,
    ttl
}
"""
