ISSUE_OTP_SCRIPT = """
if redis.call('EXISTS', KEYS[2]) == 1 then
    return {0, redis.call('TTL', KEYS[2])}
end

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


VERIFY_OTP_SCRIPT = """
if redis.call('EXISTS', KEYS[1]) == 0 then
    return {0, 0}
end

local challenge = redis.call(
    'HGET', KEYS[1], 'challenge_id'
)

if challenge ~= ARGV[1] then
    return {4, 0}
end

local attempts = tonumber(
    redis.call('HGET', KEYS[1], 'attempts')
)

local maximum = tonumber(
    redis.call('HGET', KEYS[1], 'max_attempts')
)

if attempts >= maximum then
    return {3, 0}
end

local expected = redis.call(
    'HGET', KEYS[1], 'digest'
)

if expected == ARGV[2] then
    redis.call('DEL', KEYS[1])
    return {1, maximum - attempts}
end

attempts = redis.call(
    'HINCRBY', KEYS[1], 'attempts', 1
)

local remaining = maximum - attempts

if remaining <= 0 then
    return {3, 0}
end

return {2, remaining}
"""
