FORMAT="short"
MAX_DURATION=180
NARRATION={
    "S1_Beam": [
        "This beam is bending inside a computer. Every color and displacement comes from a numerical calculation. How does the computer predict the response of an object with infinitely many possible points?",
        "Replace the continuous beam with a mesh of triangles. Each node can move in two directions. Inside each triangle, approximate the displacement using a linear function of its three corner displacements. Now we have a finite number of unknowns."
    ],
    "S2_Element": [
        "Zoom into one triangle. As its corners move, the triangle changes shape. The displacement gradients give us strain. The material's elastic law converts strain into stress.",
        "Combine the geometry, the elastic properties and the thickness into a small stiffness matrix. This triangle has six displacement degrees of freedom. Its six by six matrix relates nodal displacements to forces."
    ],
    "S3_Assemble": [
        "Repeat that calculation for every triangle. Neighboring elements share nodes, so add their stiffness contributions into the same rows and columns of one global matrix. Watch the matrix build alongside the mesh.",
        "Clamp the left end by setting both displacement components there to zero. Apply a fifteen kilonewton transverse load, distributed across the opposite end. Solve the remaining system for the unknown displacements. Every node now has a calculated position."
    ],
    "S4_Reveal": [
        "Increase the load gradually. The colors show the calculated equivalent stress, not temperature. Stress concentrates toward the fixed end, where the bending moment is largest.",
        "The actual tip movement is about one millimeter; the deformation is magnified five hundred times so we can see it. This is a small strain, linear elastic model, not a prediction of fracture.",
        "From a continuous solid to triangles, a matrix, and a displacement field. That is the finite element method."
    ]
}
SCENE_ORDER=list(NARRATION)
