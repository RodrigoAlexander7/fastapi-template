'use client'

import { Suspense, useState, useEffect } from 'react';
import { Canvas } from '@react-three/fiber';
import { Llama } from './Llama';
import { useRouter } from 'next/navigation'

export default function Hero() {
    const router = useRouter()
    const [isLargeScreen, setIsLargeScreen] = useState(false);

    useEffect(() => {
        // Set initial value
        setIsLargeScreen(window.innerWidth >= 1024);

        // Listen for window resize
        const handleResize = () => {
            setIsLargeScreen(window.innerWidth >= 1024);
        };

        window.addEventListener('resize', handleResize);
        return () => window.removeEventListener('resize', handleResize);
    }, []);

    // Llama configuration based on screen size
    const llamaConfig = isLargeScreen
        ? {
            scale: [1.86, 1.86, 1.86] as [number, number, number],
            position: [1.5, -2.1, 1] as [number, number, number],
            rotation: [0, -Math.PI / 3, 0] as [number, number, number],
        }
        : {
            scale: [1.6, 1.6, 1.6] as [number, number, number],
            position: [0.3, -1.3, 0] as [number, number, number],
            rotation: [0, -Math.PI / 3, 0] as [number, number, number],
        };

    return (
        <div
            data-hero-root
            style={{
                position: 'relative',
                width: '100%',
                height: '100%',
                background: '#212121',
                boxSizing: 'border-box',
                display: 'flex',
                flexDirection: 'column',
            }}
        >
            {/* Canvas Container - Responsive */}
            <div
                data-hero-canvas
                style={{
                    width: '100%',
                    position: 'relative',
                }}
            >
                <Canvas
                    camera={{ position: [0, 0, 4], fov: 45 }}
                    style={{
                        width: '100%',
                        height: '100%',
                        display: 'block',
                    }}
                    gl={{ alpha: true }}
                >
                    {/* @ts-ignore */}
                    <ambientLight intensity={0.5} />
                    {/* @ts-ignore */}
                    <pointLight position={[10, 10, 10]} />

                    <Suspense fallback={null}>
                        <Llama
                            scale={llamaConfig.scale}
                            position={llamaConfig.position}
                            rotation={llamaConfig.rotation}
                        />
                    </Suspense>
                </Canvas>
            </div>

            {/* Text Content - Responsive */}
            <div
                data-hero-text
                style={{
                    width: '100%',
                    padding: '40px 20px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'center',
                    alignItems: 'center',
                    textAlign: 'center',
                    color: '#fff',
                }}
            >
                <div
                    className="hero-text-content"
                    style={{
                        display: 'flex',
                        flexDirection: 'column',
                        justifyContent: 'center',
                        alignItems: 'center',
                        maxWidth: '600px',
                    }}
                >
                    <h1
                        style={{
                            fontSize: 'clamp(1.75rem, 5vw, 2.5rem)',
                            fontWeight: '500',
                            marginBottom: '24px',
                            lineHeight: '1.2',
                            color: '#fff',
                        }}
                    >
                        Welcome to Paqocha
                    </h1>
                    <p
                        style={{
                            fontSize: 'clamp(1rem, 3vw, 1.125rem)',
                            color: '#b0b0b0',
                            marginBottom: '32px',
                            maxWidth: '500px',
                            lineHeight: '1.8',
                        }}
                    >
                        Where Ancestral Heritage meets the Future of AI.
                    </p>
                    <button
                        className="px-6 py-2 rounded-full font-semibold transition-all duration-200 hover:opacity-90"
                        style={{
                            backgroundColor: 'var(--secondary)',
                            color: 'var(--background)',
                        }}
                        onClick={() => router.push('/en')}
                    >
                        Get Started
                    </button>
                </div>
            </div>

            {/* Media Query Styles for Desktop */}
            <style>{`
                div[data-hero-root] {
                    overflow-y: auto;
                    overflow-x: hidden;
                }

                div[data-hero-canvas] {
                    height: 400px;
                    flex-shrink: 0;
                }

                @media (min-width: 1024px) {
                    div[data-hero-root] {
                        overflow: hidden;
                    }

                    div[data-hero-canvas] {
                        position: absolute !important;
                        top: 0;
                        left: 0;
                        width: 100% !important;
                        height: 100% !important;
                        z-index: 0;
                        flex: 1 1 0% !important;
                        flex-shrink: 1 !important;
                    }
                    
                    div[data-hero-text] {
                        position: absolute !important;
                        top: 0;
                        left: 0;
                        width: 100% !important;
                        height: 100% !important;
                        padding: 60px 80px 60px 170px !important;
                        text-align: left !important;
                        align-items: flex-start !important;
                        z-index: 10;
                    }
                    
                    div[data-hero-text] h1,
                    div[data-hero-text] p {
                        text-align: left !important;
                    }

                    .hero-text-content {
                        align-items: flex-start !important;
                    }
                }
            `}</style>
        </div>
    );
}