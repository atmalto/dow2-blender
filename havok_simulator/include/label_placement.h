#ifndef HAVOK_SCENE_APP_LABEL_PLACEMENT_H
#define HAVOK_SCENE_APP_LABEL_PLACEMENT_H

#include "body_render_state.h"

// Where a viewport label is drawn: centred above its anchor point by a fixed number of screen pixels (spec Q4).
namespace label_placement
{
    // World position of the middle of the drawn shape: the body position plus the shape's local bounding-box
    // centre (hull points or capsule axis), turned by the body's rotation. Boxes, spheres and wedges are centred.
    void compute_shape_centre_in_world(const BodyRenderState& body, float world[3]);

    const int kLabelRisePixels = 18;

    struct LabelPlacement
    {
        int x;
        int y;
    };

    // OpenGL conventions: column-major matrices, viewport {x, y, width, height}, window origin at the bottom left.
    // False when the point is behind the camera.
    bool project_to_window(
        const double modelview[16],
        const double projection[16],
        const int viewport[4],
        const double world[3],
        double window[3]);

    // Widget coordinates (origin top left) of the text baseline start, for renderText(x, y, text).
    LabelPlacement place_label_above(const double window[3], int viewport_height, int text_width);
}

#endif
