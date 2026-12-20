BUDGET_HELPERS = """
local function read_budget(key)
    local raw = redis.call('GET', key)

    if not raw then
        return 0, 0
    end

    local current = tonumber(raw)
    local ttl = redis.call('TTL', key)

    if not current or current < 0 or current % 1 ~= 0 or ttl < 0 then
        error('Invalid OTP security budget state')
    end

    return current, math.max(1, ttl)
end

local function consume_budget(key, current, window)
    if current == 0 and redis.call('EXISTS', key) == 0 then
        redis.call('SET', key, 1, 'EX', window)
        return 1
    end

    return redis.call('INCR', key)
end
"""


ISSUE_OTP_SCRIPT = BUDGET_HELPERS + """
if redis.call('EXISTS', KEYS[2]) == 1 then
    return {0, math.max(1, redis.call('TTL', KEYS[2]))}
end

local issuance_limit = tonumber(ARGV[6])
local issuance_window = tonumber(ARGV[7])
local verification_limit = tonumber(ARGV[8])

local issued, issuance_ttl = read_budget(KEYS[3])
local attempted, verification_ttl = read_budget(KEYS[4])

local retry_after = 0

if issued >= issuance_limit then
    retry_after = issuance_ttl
end

if attempted >= verification_limit then
    retry_after = math.max(retry_after, verification_ttl)
end

if retry_after > 0 then
    return {2, retry_after}
end

redis.call('HGET', KEYS[1], 'challenge_id')

consume_budget(KEYS[3], issued, issuance_window)

redis.call(
    'HSET',
    KEYS[1],
    'challenge_id', ARGV[1],
    'digest', ARGV[2],
    'attempts', 0,
    'max_attempts', ARGV[5]
)

redis.call('EXPIRE', KEYS[1], tonumber(ARGV[3]))

redis.call(
    'SET',
    KEYS[2],
    ARGV[1],
    'EX',
    tonumber(ARGV[4])
)

return {1, tonumber(ARGV[3])}
"""


VERIFY_OTP_SCRIPT = BUDGET_HELPERS + """
if redis.call('EXISTS', KEYS[1]) == 0 then
    return {0, 0, 0}
end

local challenge = redis.call(
    'HGET', KEYS[1], 'challenge_id'
)

if challenge ~= ARGV[1] then
    return {4, 0, 0}
end

local attempts = tonumber(
    redis.call('HGET', KEYS[1], 'attempts')
)

local maximum = tonumber(
    redis.call('HGET', KEYS[1], 'max_attempts')
)

if not attempts or not maximum or attempts < 0 or maximum < 1 then
    error('Invalid OTP challenge state')
end

local limit = tonumber(ARGV[3])
local window = tonumber(ARGV[4])

local current, ttl = read_budget(KEYS[2])

if current >= limit then
    return {3, 0, ttl}
end

if attempts >= maximum then
    return {3, 0, 0}
end

local updated = consume_budget(KEYS[2], current, window)
local cumulative_remaining = math.max(0, limit - updated)

if ARGV[2] == '1' then
    redis.call('DEL', KEYS[1])

    return {
        1,
        math.min(maximum - attempts, cumulative_remaining),
        0
    }
end

attempts = redis.call(
    'HINCRBY', KEYS[1], 'attempts', 1
)

local remaining = math.min(
    maximum - attempts,
    cumulative_remaining
)

if cumulative_remaining <= 0 then
    return {
        3,
        0,
        math.max(1, redis.call('TTL', KEYS[2]))
    }
end

if remaining <= 0 then
    return {3, 0, 0}
end

return {2, remaining, 0}
"""

REVOKE_CHALLENGE_SCRIPT = """
local challenge = redis.call(
    'HGET', KEYS[1], 'challenge_id'
)

if not challenge or challenge ~= ARGV[1] then
    return 0
end

redis.call('DEL', KEYS[1])

local cooldown = redis.call('GET', KEYS[2])

if cooldown and cooldown == ARGV[1] then
    redis.call('DEL', KEYS[2])
end

return 1
"""