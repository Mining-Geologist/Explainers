# One spoken chunk per animation beat.
NARRATION = {
    "S1_SamplingBias": [
        "Imagine a gold exploration program. Start with sixteen widely spaced samples. Their colours represent measured gold grades, from blue at the low end to warm yellow at the high end.",
        "Now we discover an interesting zone and drill much more densely around it. Twenty additional samples arrive, all relatively high grade. The arithmetic mean rises to four point seven zero grams per tonne.",
        "But look at the map. More than half of our measurements now sit in this small part of the domain. Did the entire deposit become richer, or did we simply spend more time sampling the interesting part?",
        "Cell declustering does not change a single assay. It changes how much influence each observation has when we calculate global statistics. Watch how a simple moving grid can do that."
    ],
    "S2_OneCellOneVote": [
        "Place a regular grid over the samples, with cells three metres wide. Highlight the occupied cells. Empty cells receive no vote. In this particular position, fifteen cells contain at least one sample.",
        "Zoom in on two of those cells. The dense cell contains twelve samples. The isolated cell contains one. With equal sample weights, the first cell gets twelve times the influence of the second.",
        "Instead, give each occupied cell an equal share of the total weight. In this grid position, each gets one fifteenth. The twelve observations in the dense cell divide that share into twelve equal parts. The isolated observation keeps the whole share.",
        "Send those weights back to the map. The ring area around each dot represents its weight. The dot itself still has exactly the same grade colour. The result is a weighted mean of two point seven three grams per tonne for this particular origin."
    ],
    "S3_MoveTheGrid": [
        "There is a catch. The placement of our grid is arbitrary. Slide it to the right. Some points cross a cell boundary, so the number of samples sharing a cell changes. Watch the rings change size as the grid moves.",
        "Shift it again, this time in both directions. Some cells become occupied, others become empty. The observations have not moved, and their grades have not changed. Only the grid has moved.",
        "Rather than choosing one lucky grid position, calculate the weights at many origins. Here we use twenty five evenly spaced offsets over one cell width in each direction. The changing coloured rows show the weight of each observation for each origin.",
        "Average the normalized weights across all twenty five origins. The final rings are no longer tied to one arbitrary grid alignment. For serious applications, use enough origins and check that the weights and statistics are stable."
    ],
    "S4_CellSize": [
        "Now another question. How large should a cell be? Shrink the cells until every observation occupies a different one. Each sample again receives the same weight, and we recover the raw arithmetic mean.",
        "Increase the cell size. Multiple clustered observations begin sharing a cell, and the influence of that dense high-grade zone decreases. A reasonable cell size should reflect the spacing in the more sparsely sampled part of the domain.",
        "If we make the grid extremely coarse, many observations share just a few cells. In the limiting case where everything lies in one cell, they all have equal weight again. So making cells ever larger is not the solution.",
        "Plot the declustered mean against cell size. Each point on the curve is calculated using twenty five origins. It falls, then fluctuates, and eventually tends back toward the raw mean. Here a three metre cell is a reasonable illustrative choice near the low region of the curve, not a unique optimum."
    ],
    "S5_Statistics": [
        "Look at the same measurements again. With equal weights, the twenty samples in the high-grade cluster account for nearly fifty six percent of the statistical mass. With our averaged three metre weights, they account for about sixteen percent.",
        "Now watch the histogram transform. No sample has been deleted, and no grade has been edited. We have simply redistributed probability mass according to the sampling geometry. The high-grade bars shrink and the lower-grade bars grow.",
        "The raw mean is four point seven zero. The declustered mean is two point seven nine grams per tonne. That is a large change in this deliberately biased synthetic example. It is not a guarantee that we have discovered the true deposit mean.",
        "The same weights can be used for representative global statistics, including a weighted distribution and weighted quantiles. The purpose is not to force the mean downward. If low grades had been preferentially sampled, declustering could instead increase it."
    ],
    "S6_ThreeDimensions": [
        "In a real resource project, samples have east, north and elevation coordinates. Replace the flat cells with three dimensional boxes. Here is a separate, smaller demonstration. Four samples share one occupied volume, while three other volumes contain just one sample each.",
        "Each occupied volume receives one quarter of the total weight. The four clustered samples each get one sixteenth, while each singleton gets one quarter. The exact same cell-weight logic works in three dimensions.",
        "In practice, the cell dimensions and orientation should reflect the geometry of sampling and the domain. Consider compositing and comparable sample support first. Separate geological populations appropriately, and test cell sizes and origin sensitivity.",
        "Return to our original question. More samples in one place should not automatically mean more influence over the entire domain. Cell declustering lets the spatial distribution, rather than the drilling intensity alone, help determine the statistics."
    ]
}

SCENE_ORDER = list(NARRATION)
