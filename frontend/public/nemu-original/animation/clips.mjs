export const animationConfig = {
    transition: 0.38,
    idleInterval: [8, 18],
    speed: 1,
    clips: {
        idle: {
            duration: 4,
            loop: true,
            frames: [
                [0, {}],
                [1, {headRoll: .025, bodyHeight: .025}],
                [2, {headRoll: -.025}],
                [3, {bodyHeight: .025}],
                [4, {}]
            ]
        },
        sit: {
            duration: 1.4,
            loop: false,
            frames: [
                [0, {}],
                [.25, {headPitch: .12, hipPitch: -.2, kneePitch: .3}],
                [.75, {hipPitch: -.9, kneePitch: 1.1, bodyHeight: -.45}],
                [1.4, {hipPitch: -1.15, kneePitch: 1.35, anklePitch: -.2, bodyHeight: -.65}]
            ]
        },
        stretch: {
            duration: 3.2,
            loop: false,
            frames: [
                [0, {}],
                [.6, {shoulderLift: .5, headPitch: -.08}],
                [1.3, {shoulderLift: 1.4, elbowBend: .3, headPitch: -.2, bodyHeight: .08, eyeScale: .4}],
                [2.1, {shoulderLift: 1.2, headPitch: -.15}],
                [3.2, {}]
            ]
        },
        curious: {
            duration: 2.6,
            loop: false,
            frames: [
                [0, {}],
                [.45, {headRoll: .24, headPitch: .08}],
                [1.6, {headRoll: .18, headPitch: .12}],
                [2.6, {}]
            ]
        },
        happy: {
            duration: 2.4,
            loop: false,
            frames: [
                [0, {}],
                [.35, {smile: 1, shoulderLift: .35, bodyHeight: .12}],
                [.7, {smile: 1, bodyHeight: 0}],
                [1.1, {smile: 1, bodyHeight: .08, headRoll: .12}],
                [1.8, {smile: .8}],
                [2.4, {}]
            ]
        },
        angry: {
            duration: 2,
            loop: false,
            frames: [
                [0, {}],
                [.25, {headPitch: -.14, eyeScale: .45, eyeTilt: .3, elbowBend: .75, anger: 1}],
                [1.2, {headPitch: -.14, eyeScale: .45, eyeTilt: .3, elbowBend: .75, anger: 1}],
                [2, {eyeScale: .48, eyeTilt: .3, anger: 1}]
            ]
        },
        sleep: {
            duration: 3,
            loop: false,
            frames: [
                [0, {hipPitch: -1.15, kneePitch: 1.35, bodyHeight: -.65}],
                [1, {hipPitch: -1.15, kneePitch: 1.35, bodyHeight: -.65, headPitch: .2, eyeScale: .4}],
                [3, {hipPitch: -1.15, kneePitch: 1.35, bodyHeight: -.65, headPitch: .3, headRoll: .25, eyeScale: .06, sleeping: 1}]
            ]
        },
        dragging: {
            duration: 1.6,
            loop: true,
            frames: [
                [0, {hipPitch: .15, kneePitch: .25, shoulderLift: .2}],
                [.4, {hipPitch: .25, kneePitch: .4, bodyRoll: .09}],
                [.8, {hipPitch: .15, kneePitch: .25}],
                [1.2, {hipPitch: .05, kneePitch: .15, bodyRoll: -.09}],
                [1.6, {hipPitch: .15, kneePitch: .25, shoulderLift: .2}]
            ]
        },
        landing: {
            duration: .9,
            loop: false,
            frames: [
                [0, {bodyHeight: .12}],
                [.18, {bodyHeight: -.16, kneePitch: .35, hipPitch: -.18}],
                [.4, {bodyHeight: .06, kneePitch: .1}],
                [.65, {bodyHeight: -.025}],
                [.9, {}]
            ]
        }
    }
};
