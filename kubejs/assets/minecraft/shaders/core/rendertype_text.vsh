#version 150

// Expedition Guild: vanilla 1.20.1's shader, plus light ink on dark panels.
// Lightman's Currency writes 0x404040 on its screens. While one of them floats
// (kubejs/client_scripts/eg_shop_scene.js) the fog colour, which does nothing in
// a GUI, holds a mark, and that one grey turns light. Nothing else changes.

#moj_import <fog.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat3 IViewRotMat;
uniform int FogShape;

out float vertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;
flat out float egsfInk;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);

    vertexDistance = fog_distance(ModelViewMat, IViewRotMat * Position, FogShape);
    vertexColor = Color * texelFetch(Sampler2, UV2 / 16, 0);
    texCoord0 = UV0;
    // 64 of 255 in all three; the shadow of white text is 63
    vec3 egsfOff = abs(Color.rgb * 255.0 - vec3(64.0));
    egsfInk = max(egsfOff.r, max(egsfOff.g, egsfOff.b)) < 0.5 ? 1.0 : 0.0;
}
