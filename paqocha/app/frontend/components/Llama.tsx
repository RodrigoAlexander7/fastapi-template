'use client'

import { useEffect } from 'react';
import { useGLTF, Float } from '@react-three/drei';
import * as THREE from 'three';

interface LlamaProps {
    url?: string;
    scale?: [number, number, number];
    position?: [number, number, number];
    rotation?: [number, number, number];
}

export function Llama({ 
    url = '/models/llama.glb',
    scale = [1.86, 1.86, 1.86],
    position = [1.5, -2.1, 1],
    rotation = [0, -Math.PI / 3, 0]
}: LlamaProps) {
    const { scene } = useGLTF(url);

    useEffect(() => {
        scene.traverse((child) => {
            if (child instanceof THREE.Mesh) {
                child.material.transparent = true;
                child.material.opacity = 0;

                const wireframe = new THREE.WireframeGeometry(child.geometry);
                const line = new THREE.LineSegments(
                    wireframe,
                    new THREE.LineBasicMaterial({ color: 0xffffff, linewidth: 1.5 })
                );
                child.add(line);
            }
        });
    }, [scene]);

    return (
        <Float speed={1.5} rotationIntensity={0.3} floatIntensity={0.5}>
            {/* @ts-ignore */}
            <primitive
                object={scene}
                scale={scale}
                position={position}
                rotation={rotation}
            />
        </Float>
    );
}

useGLTF.preload('/models/llama.glb');