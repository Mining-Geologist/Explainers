FORMAT="short"
MAX_DURATION=180
NARRATION={
    "S1_Flow": [
        "There is no water surface in this simulation. Just twelve hundred moving particles. Yet a collapsing column turns into a wave, strikes the wall, and splashes upward. How does a computer get fluid motion from individual points?",
        "Each particle carries a mass, a position and a velocity. Rather than storing fluid properties on a fixed grid, we estimate them from the moving particles themselves. Follow this highlighted particle into the flow."
    ],
    "S2_Density": [
        "Draw a circle around the particle. Only neighbors within this support radius contribute to its density. The smoothing kernel gives closer neighbors more weight, and smoothly falls to zero at the boundary.",
        "Multiply every kernel value by the particle mass and add them together, including the particle itself. These are the actual contributions from the simulation. When particles crowd together, the density rises."
    ],
    "S3_Forces": [
        "The fluid resists compression. In this simplified weakly compressible model, pressure rises when density exceeds its reference value. A symmetric pressure force pushes interacting particles apart.",
        "Pressure alone is not enough. Viscosity reduces relative motion between neighbors, and gravity accelerates every particle downward. Walls prevent particles from escaping the tank.",
        "Calculate all the accelerations from the current state, update all velocities and then positions, and rebuild the neighborhoods. Each step is only one millisecond."
    ],
    "S4_DamBreak": [
        "Release the column. Watch the computed density and velocity change as the particles rush across the floor. The front reaches the opposite wall, climbs, and falls back. The motion is calculated, not drawn by hand.",
        "A surface can also be visualized by smoothing the particle distribution into a continuous field. Here the shaded water is a visualization of the very same particles, not a separate fluid simulation.",
        "This is a two-dimensional educational SPH model, with simplified wall collisions. The remarkable part is that waves and splashes emerge from repeated local interactions. No wave shape was prescribed."
    ]
}
SCENE_ORDER=list(NARRATION)
