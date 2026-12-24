import { useRef } from "react"
import { useFrame } from "@react-three/fiber"
import { RoundedBox } from "@react-three/drei"
import * as THREE from "three"
import { nemuModelConfig as config } from "../../config/nemuModel"

interface NemuModelProps {
    reducedMotion?: boolean
}

export default function NemuModel({
    reducedMotion = false
}: NemuModelProps) {
    const root = useRef<THREE.Group>(null)
    const head = useRef<THREE.Group>(null)
    const leftArm = useRef<THREE.Group>(null)
    const rightArm = useRef<THREE.Group>(null)
    const eyes = useRef<THREE.Group>(null)

    const { colors, materials, dimensions, motion } = config

    useFrame((state, delta) => {
        if (reducedMotion) return

        const time = state.clock.elapsedTime
        const damping = 1 - Math.exp(-motion.damping * delta)

        if (root.current) {
            root.current.position.y =
                Math.sin(time * motion.floatSpeed) *
                motion.floatAmplitude
        }

        if (head.current) {
            head.current.rotation.y = THREE.MathUtils.lerp(
                head.current.rotation.y,
                state.pointer.x * motion.trackingStrength,
                damping
            )

            head.current.rotation.x = THREE.MathUtils.lerp(
                head.current.rotation.x,
                -state.pointer.y * motion.trackingStrength * 0.5,
                damping
            )
        }

        if (leftArm.current) {
            leftArm.current.rotation.z =
                -0.14 + Math.sin(time * 1.4) * 0.035
        }

        if (rightArm.current) {
            rightArm.current.rotation.z =
                0.14 - Math.sin(time * 1.4) * 0.035
        }

        if (eyes.current) {
            const phase = time % 5.2
            const blink = phase > 5
                ? Math.max(0.08, Math.abs(phase - 5.1) * 10)
                : 1

            eyes.current.scale.y = blink
        }
    })

    return (
        <group ref={root}>
            <group position={[0, 1.1, 0]} ref={head}>
                <RoundedBox
                    args={[...dimensions.head]}
                    radius={0.32}
                    smoothness={8}
                >
                    <meshStandardMaterial
                        color={colors.shell}
                        roughness={materials.shellRoughness}
                        metalness={materials.shellMetalness}
                    />
                </RoundedBox>

                <RoundedBox
                    args={[...dimensions.visor]}
                    radius={0.22}
                    smoothness={8}
                    position={[0, -0.015, 0.52]}
                >
                    <meshPhysicalMaterial
                        color={colors.visor}
                        roughness={materials.visorRoughness}
                        metalness={materials.visorMetalness}
                        clearcoat={1}
                        clearcoatRoughness={0.08}
                    />
                </RoundedBox>

                <group ref={eyes} position={[0, 0.04, 0.655]}>
                    {[-0.32, 0.32].map(x => (
                        <RoundedBox
                            key={x}
                            args={[0.17, 0.29, 0.035]}
                            radius={0.08}
                            smoothness={6}
                            position={[x, 0, 0]}
                        >
                            <meshStandardMaterial
                                color={colors.eyes}
                                emissive={colors.eyes}
                                emissiveIntensity={1.6}
                                toneMapped={false}
                            />
                        </RoundedBox>
                    ))}
                </group>

                <RoundedBox
                    args={[0.22, 0.045, 0.025]}
                    radius={0.02}
                    position={[0, -0.21, 0.66]}
                >
                    <meshStandardMaterial
                        color={colors.eyes}
                        emissive={colors.eyes}
                        emissiveIntensity={1.1}
                    />
                </RoundedBox>

                {[-1, 1].map(side => (
                    <group
                        key={side}
                        position={[side * 0.84, 0, 0]}
                        rotation={[0, 0, Math.PI / 2]}
                    >
                        <mesh>
                            <cylinderGeometry args={[0.29, 0.29, 0.16, 48]} />
                            <meshStandardMaterial
                                color={colors.metal}
                                metalness={0.75}
                                roughness={0.25}
                            />
                        </mesh>

                        <mesh position={[0, side * 0.09, 0]}>
                            <cylinderGeometry args={[0.19, 0.19, 0.05, 32]} />
                            <meshStandardMaterial
                                color={colors.accent}
                                emissive={colors.accent}
                                emissiveIntensity={0.25}
                            />
                        </mesh>
                    </group>
                ))}

                <group position={[0, 0.75, 0]}>
                    <mesh position={[0, 0.09, 0]}>
                        <cylinderGeometry args={[0.035, 0.045, 0.3, 24]} />
                        <meshStandardMaterial color={colors.metal} />
                    </mesh>

                    <mesh position={[0, 0.27, 0]}>
                        <sphereGeometry args={[0.095, 32, 32]} />
                        <meshStandardMaterial
                            color={colors.accent}
                            emissive={colors.accent}
                            emissiveIntensity={0.8}
                        />
                    </mesh>
                </group>
            </group>

            <mesh position={[0, 0.35, 0]}>
                <cylinderGeometry args={[0.21, 0.24, 0.28, 32]} />
                <meshStandardMaterial
                    color={colors.joints}
                    metalness={0.6}
                    roughness={0.3}
                />
            </mesh>

            <RoundedBox
                args={[...dimensions.body]}
                radius={0.25}
                smoothness={8}
                position={[0, -0.23, 0]}
            >
                <meshStandardMaterial
                    color={colors.shell}
                    metalness={0.2}
                    roughness={0.28}
                />
            </RoundedBox>

            <mesh position={[0, -0.15, 0.365]}>
                <circleGeometry args={[0.19, 48]} />
                <meshStandardMaterial
                    color={colors.joints}
                    metalness={0.5}
                />
            </mesh>

            <mesh position={[0, -0.15, 0.375]}>
                <circleGeometry args={[0.12, 48]} />
                <meshStandardMaterial
                    color={colors.core}
                    emissive={colors.core}
                    emissiveIntensity={1.4}
                />
            </mesh>

            {[-1, 1].map(side => (
                <group
                    key={side}
                    ref={side === -1 ? leftArm : rightArm}
                    position={[side * 0.59, 0.04, 0]}
                    rotation={[0, 0, side * 0.14]}
                >
                    <mesh>
                        <sphereGeometry args={[0.15, 32, 32]} />
                        <meshStandardMaterial color={colors.joints} />
                    </mesh>

                    <RoundedBox
                        args={[...dimensions.arm]}
                        radius={0.13}
                        position={[0, -0.32, 0]}
                    >
                        <meshStandardMaterial
                            color={colors.shell}
                            roughness={0.25}
                            metalness={0.15}
                        />
                    </RoundedBox>

                    <mesh position={[0, -0.73, 0]}>
                        <sphereGeometry args={[0.145, 32, 32]} />
                        <meshStandardMaterial color={colors.joints} />
                    </mesh>
                </group>
            ))}

            {[-1, 1].map(side => (
                <group
                    key={side}
                    position={[side * 0.25, -0.95, 0]}
                >
                    <RoundedBox
                        args={[...dimensions.leg]}
                        radius={0.12}
                    >
                        <meshStandardMaterial
                            color={colors.shell}
                            roughness={0.25}
                        />
                    </RoundedBox>

                    <RoundedBox
                        args={[...dimensions.foot]}
                        radius={0.1}
                        position={[0, -0.31, 0.13]}
                    >
                        <meshStandardMaterial
                            color={colors.shell}
                            roughness={0.3}
                        />
                    </RoundedBox>
                </group>
            ))}
        </group>
    )
}
