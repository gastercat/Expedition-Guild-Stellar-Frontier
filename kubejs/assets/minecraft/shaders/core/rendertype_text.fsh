#version 150

// Expedition Guild: vanilla 1.20.1's shader, plus light ink on dark panels.
// Lightman's Currency writes 0x404040 on its screens. While one of them floats
// (kubejs/client_scripts/eg_shop_scene.js) the fog colour, which does nothing in
// a GUI, holds a mark, and that one grey turns light. Nothing else changes.

#moj_import <fog.glsl>

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
flat in float egsfInk;

out vec4 fragColor;

void main() {
    vec4 color = texture(Sampler0, texCoord0) * vertexColor * ColorModulator;
    if (color.a < 0.1) {
        discard;
    }
    vec3 egsfMark = abs(FogColor.rgb - vec3(0.1234, 0.5678, 0.9012));
    if (egsfInk > 0.5 && max(egsfMark.r, max(egsfMark.g, egsfMark.b)) < 0.001) {
        color.rgb = vec3(0.93, 0.90, 0.82);
    }
    fragColor = linear_fog(color, vertexDistance, FogStart, FogEnd, FogColor);
}
