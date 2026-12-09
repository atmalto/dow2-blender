#include "label_placement.h"

namespace label_placement
{
    void compute_shape_centre_in_world(const BodyRenderState& body, float world[3])
    {
        float local[3] = { 0.0f, 0.0f, 0.0f };

        if (body.shape_type == BodyRenderState::ShapeConvexHull && body.mesh_vertices.size() >= 3)
        {
            float low[3] = { body.mesh_vertices[0], body.mesh_vertices[1], body.mesh_vertices[2] };
            float high[3] = { low[0], low[1], low[2] };

            for (std::size_t first = 3; first + 2 < body.mesh_vertices.size(); first += 3)
            {
                for (int axis = 0; axis < 3; ++axis)
                {
                    const float value = body.mesh_vertices[first + axis];
                    low[axis] = value < low[axis] ? value : low[axis];
                    high[axis] = value > high[axis] ? value : high[axis];
                }
            }
            for (int axis = 0; axis < 3; ++axis)
            {
                local[axis] = (low[axis] + high[axis]) * 0.5f;
            }
        }
        else if (body.shape_type == BodyRenderState::ShapeCapsule)
        {
            for (int axis = 0; axis < 3; ++axis)
            {
                local[axis] = (body.capsule_vertices[axis] + body.capsule_vertices[3 + axis]) * 0.5f;
            }
        }

        // Rotate by the unit quaternion (x, y, z, w): v + 2w(q x v) + 2 q x (q x v).
        const float qx = body.rotation[0];
        const float qy = body.rotation[1];
        const float qz = body.rotation[2];
        const float qw = body.rotation[3];
        const float cx = qy * local[2] - qz * local[1];
        const float cy = qz * local[0] - qx * local[2];
        const float cz = qx * local[1] - qy * local[0];
        const float dx = qy * cz - qz * cy;
        const float dy = qz * cx - qx * cz;
        const float dz = qx * cy - qy * cx;

        world[0] = body.position[0] + local[0] + 2.0f * (qw * cx + dx);
        world[1] = body.position[1] + local[1] + 2.0f * (qw * cy + dy);
        world[2] = body.position[2] + local[2] + 2.0f * (qw * cz + dz);
    }

    bool project_to_window(
        const double modelview[16],
        const double projection[16],
        const int viewport[4],
        const double world[3],
        double window[3])
    {
        const double point[4] = { world[0], world[1], world[2], 1.0 };
        double eye[4];
        double clip[4];

        for (int row = 0; row < 4; ++row)
        {
            eye[row] = 0.0;
            for (int column = 0; column < 4; ++column)
            {
                eye[row] += modelview[column * 4 + row] * point[column];
            }
        }
        for (int row = 0; row < 4; ++row)
        {
            clip[row] = 0.0;
            for (int column = 0; column < 4; ++column)
            {
                clip[row] += projection[column * 4 + row] * eye[column];
            }
        }

        if (clip[3] <= 1.0e-9)
        {
            return false;
        }

        window[0] = viewport[0] + viewport[2] * (clip[0] / clip[3] * 0.5 + 0.5);
        window[1] = viewport[1] + viewport[3] * (clip[1] / clip[3] * 0.5 + 0.5);
        window[2] = clip[2] / clip[3] * 0.5 + 0.5;
        return true;
    }

    LabelPlacement place_label_above(const double window[3], int viewport_height, int text_width)
    {
        LabelPlacement placement;

        placement.x = static_cast<int>(window[0] + 0.5) - text_width / 2;
        placement.y = viewport_height - static_cast<int>(window[1] + 0.5) - kLabelRisePixels;
        return placement;
    }
}
