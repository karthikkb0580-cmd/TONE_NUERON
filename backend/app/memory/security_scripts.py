CONSUME_BUDGET_SCRIPT = """
local key = KEYS[1]
local limit = tonumber(ARGV[1])
local window = tonumber(ARGV[2])

local current = tonumber(redis.call("GET", key) or "0")

if current >= limit then
    return {
        0,
        0,
        redis.call("TTL", key)
    }
end

local updated = redis.call("INCR", key)

if updated == 1 then
    redis.call("EXPIRE", key, window)
end

return {
    1,
    limit - updated,
    redis.call("TTL", key)
}
"""


READ_BUDGET_SCRIPT = """
local key = KEYS[1]
local limit = tonumber(ARGV[1])

local current = tonumber(redis.call("GET", key) or "0")
local remaining = math.max(0, limit - current)
local ttl = redis.call("TTL", key)

if current >= limit then
    return {0, remaining, ttl}
end

return {1, remaining, ttl}
"""
