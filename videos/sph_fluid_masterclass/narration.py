FORMAT="landscape"
NARRATION={
    "S1_Opening": [
        "Every splash in this scene is a calculation. There is no animated water texture and no prescribed wave. Thousands of points are moving because the computer repeatedly calculates the interactions between them. The colors represent their actual speed. Watch the front strike the wall, climb, and collapse back into the tank.",
        "Today we will build a two dimensional fluid model from the ground up, then run the same mathematical method in a three dimensional tank. We will calculate a real particle's density and acceleration, compare several fluid parameters under controlled conditions, and watch those choices change the result.",
        "Freeze the simulation. These particles are not atoms or little rigid balls. Each represents a small moving parcel of fluid. It carries a fixed mass, a position, and a velocity. Its local density and pressure are estimated from its changing neighborhood."
    ],
    "S2_Continuum": [
        "Fluid mechanics starts with conservation laws. As a continuous fluid moves, mass cannot spontaneously appear or disappear. The material derivative follows the moving fluid. Compression raises density and expansion lowers it. In a particle method, mass stays fixed while the estimated density and volume of a parcel can change.",
        "The momentum equation says acceleration comes from a pressure gradient, viscous stresses, and external forces such as gravity. In a simplified constant viscosity model we can express viscous diffusion using the Laplacian of velocity. Pressure accelerates fluid from high pressure toward low pressure. Viscosity smooths velocity differences.",
        "Instead of approximating derivatives at fixed grid locations, smoothed particle hydrodynamics moves with the material. The derivative of position is velocity, and the derivative of velocity is acceleration. We must approximate the density and spatial derivatives using nearby particles.",
        "We use weak compressibility here. Rather than enforcing perfect incompressibility through a global pressure equation, we calculate pressure from density. That makes the algorithm easier to understand, but the choice of pressure law and boundary conditions is important."
    ],
    "S3_Kernel": [
        "How can discrete points approximate a smooth field? Put a bell shaped weight around one point. The weight is highest at the center and falls gradually with distance. Outside a chosen radius the weight is exactly zero. This is compact support.",
        "We use the Wendland C two kernel. Define q as distance divided by the full support radius H. Within the radius, the weight equals a normalization constant times one minus q to the fourth power, times one plus four q. Some references use a smoothing length h and a full support of two h. Here H means the full support.",
        "The constant is chosen so that integrating the kernel over space gives one. In two dimensions it is seven over pi H squared. Increasing H spreads the same total weight over more area. Watch the peak decrease as the support widens.",
        "Differentiate the kernel with respect to distance. The derivative is negative twenty times the normalization constant times q times one minus q cubed, divided by H. It vanishes at both the center and the edge. Multiply this derivative by the unit direction between two particles to obtain the spatial gradient.",
        "A brute force scan of twelve hundred particles would consider over one million ordered pairs. A spatial tree finds only the nearby pairs. We rebuild it as the particles move. There is no reason to compute an interaction outside the support."
    ],
    "S4_Density": [
        "Take this exact particle from the simulation at zero point four five seconds. The circle marks its support. Every illuminated point inside is a real neighbor. The particle itself contributes too, since its distance from itself is zero.",
        "The density estimate becomes a sum. For every neighbor, multiply its mass by its kernel weight at the actual distance. Add these contributions. In our two dimensional example the out of plane thickness is one meter, so we can express the equivalent volume density in kilograms per cubic meter.",
        "Watch the table fill, one term at a time. The first term is the self contribution. Other terms depend on distance, not velocity. The running total comes from the actual particle locations in this frame. We are not substituting numbers invented for an example.",
        "We calibrate the mass on the initial regular lattice so an interior particle estimates the reference density of one thousand. Near a free surface the kernel loses support and can underestimate density even without physical expansion. This is one reason free surface SPH needs careful treatment.",
        "Now advance the simulation with density colors. Crowding changes the distances and number of neighbors, and hence their contributions. Blue marks low estimated density, warmer colors mark higher estimates. Keep in mind that the value near a boundary is not a direct measurement."
    ],
    "S5_Pressure": [
        "Once we know density we need a restoring response. Our simplified equation of state sets pressure equal to the numerical sound speed squared times density above the reference value. We clip negative pressures to zero. Real SPH codes often use other equations of state and more sophisticated tensile stability treatments.",
        "Substitute the selected particle's actual density into this equation. The pressure appears in kilopascals. A larger numerical sound speed makes the pressure rise more steeply for the same density change. This parameter is not the real acoustic speed of water.",
        "To approximate the pressure gradient we use a symmetric sum. For each pair, divide each particle's pressure by its density squared. Add those quantities, multiply by the neighbor mass, and multiply by the negative kernel gradient.",
        "When we exchange the particle indices, the gradient reverses. The two equal mass particles receive equal and opposite internal forces. Their interaction cannot create net linear momentum. Watch the actual acceleration contributions accumulate tip to tail, until their resultant is visible.",
        "Pressure is only one contribution to acceleration. Compressed regions can push outward, while viscosity and gravity oppose or redirect motion. We must calculate all terms before advancing the system."
    ],
    "S6_Viscosity": [
        "Two neighboring parcels can have different velocities even if their densities are the same. Viscosity transfers momentum between them and reduces their relative motion. The faster parcel slows down relative to its neighbor while the slower one speeds up.",
        "In this discretization, the viscous acceleration is a weighted sum of neighbor velocity minus current velocity. The coefficient includes viscosity, particle mass, average density, the radial kernel derivative, and a small regularizing term in the distance denominator. Its sign is nonnegative.",
        "The blue arrows represent the actual neighbor velocities. The gold arrow is the selected particle. Watch the pair contributions to viscous acceleration accumulate as vectors. Increasing viscosity multiplies this damping term for a fixed state, although the subsequent flow will also change.",
        "Finally add gravity: zero horizontally, minus nine point eight one vertically. The sum of pressure, viscosity and gravity gives the acceleration. All particles use the same current configuration before any positions are changed.",
        "Internal pair accelerations cancel when weighted by the equal particle masses. The viscosity contribution to pair kinetic energy is nonpositive because it is proportional to minus the squared velocity difference. Walls can exchange momentum and dissipate energy, so the full tank is not an isolated system."
    ],
    "S7_Integrator": [
        "Now we have acceleration at a known position and velocity. First add acceleration times the time step to velocity. Then add the new velocity times the time step to position. This is semi implicit Euler. Here the step is one millisecond.",
        "The table shows the actual numerical step for the highlighted particle. Notice how small the position change is. Thousands of these updates together make the flow visible. The numbers come from the frozen frame and the calculated forces.",
        "If a particle crosses a tank boundary, our simple wall condition projects it back inside and reflects its outward velocity with a restitution coefficient of one quarter. A realistic wall model would also treat wall pressure, friction and missing kernel support.",
        "Rebuild the spatial tree, estimate density, evaluate pressure, add the pair forces and gravity, and advance again. This loop contains no command for a splash. The wave is an emergent consequence of all the updates.",
        "Time step matters. If particles move too far before forces are recalculated, the integration can become unstable. A typical restriction involves the support radius divided by the signal speed. Other restrictions depend on acceleration and viscosity. The chosen step is not a universal stability guarantee."
    ],
    "S8_Experiments": [
        "Here is the fun part. Start three identical particle columns at the same positions, masses, gravity, support radius and pressure law. Change only kinematic viscosity. The left run has low viscosity, the middle is our baseline, and the right has higher viscosity.",
        "Watch the simulations together at the same physical time. The colors use the same speed scale, so they are comparable. Different damping changes the wave front, splash and recirculation. The curves beneath the tanks are actual kinetic energy calculated from the moving particles.",
        "Viscosity does not directly prescribe a wave shape. It changes how relative velocities are damped, and the density and pressure fields evolve differently. Gravity is continuously converting potential energy into kinetic energy, so the curves need not decrease at every instant.",
        "Now change numerical sound speed, with viscosity unchanged. A softer pressure law permits more compression for a given pressure. A stiffer one resists it more strongly. The charts show the actual peak positive density excess relative to reference density, not a fabricated trend.",
        "Stiffer pressure is not automatically better. Faster signals can require smaller time steps. Increasing viscosity can also change the permissible explicit step. Good simulation balances resolution, material parameters, numerical stability and validation.",
        "Finally change the support radius on this frozen frame. Larger support includes more neighbors and smooths over a wider area. Smaller support is more local but uses fewer samples. Changing support in the solver also requires reconsidering spacing, mass calibration, walls and time step."
    ],
    "S9_Finale": [
        "Now run the same equations in three dimensions. This is a new simulation, not a two dimensional image extruded into a box. Every particle has three position and velocity components, and the kernel normalization becomes twenty one divided by two pi H cubed.",
        "Release the column and follow the actual computed motion from a moving camera. Speed runs from dark blue through cyan to gold and red. The tank is a wireframe so we can see the interior. Individual colors follow particle speed, not the camera angle.",
        "Watch the same solution again, switching from speed to estimated density and then pressure. These quantities are related but not identical. Speed describes motion, density estimates nearby mass, and pressure is the restoring response to compression in this model.",
        "The algorithm is a short loop. Find neighbors, sum density, evaluate pressure, add pressure and viscous accelerations plus gravity, update velocities and positions, handle walls, and repeat. The complicated motion comes from these operations.",
        "Remember the limits. This example uses a simplified pressure law, constant viscosity, clipped negative pressure and approximate walls. It does not model surface tension or turbulence closure, and it is not validated for engineering loads. More particles alone cannot fix those assumptions.",
        "Still, the central idea is remarkable. A continuous fluid can be approximated by moving parcels, and a smooth kernel connects discrete parcels to local fields. The wave is not in any single particle. It is in the interactions between them. That is smoothed particle hydrodynamics."
    ]
}
SCENE_ORDER=list(NARRATION)
