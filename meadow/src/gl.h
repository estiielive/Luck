// Loads the OpenGL 3.3 functions the program uses, plus small helpers for shaders and textures.
#pragma once
#include <GL/glcorearb.h>
#include <string>
#include "math3d.h"

#define GL_FUNCTIONS(X) \
    X(ACTIVETEXTURE, ActiveTexture) X(ATTACHSHADER, AttachShader) X(BINDBUFFER, BindBuffer) X(BINDFRAMEBUFFER, BindFramebuffer) X(BINDSAMPLER, BindSampler) X(BINDRENDERBUFFER, BindRenderbuffer) X(BLENDEQUATION, BlendEquation) \
    X(BINDTEXTURE, BindTexture) X(BINDVERTEXARRAY, BindVertexArray) X(BLENDFUNC, BlendFunc) X(BLENDFUNCSEPARATE, BlendFuncSeparate) X(BLITFRAMEBUFFER, BlitFramebuffer) X(BUFFERDATA, BufferData) \
    X(CHECKFRAMEBUFFERSTATUS, CheckFramebufferStatus) X(CLEAR, Clear) X(CLEARCOLOR, ClearColor) X(COLORMASK, ColorMask) X(COMPILESHADER, CompileShader) \
    X(CREATEPROGRAM, CreateProgram) X(CREATESHADER, CreateShader) X(DELETEPROGRAM, DeleteProgram) X(DELETESHADER, DeleteShader) X(DELETETEXTURES, DeleteTextures) \
    X(DELETEFRAMEBUFFERS, DeleteFramebuffers) X(DELETERENDERBUFFERS, DeleteRenderbuffers) X(DEPTHFUNC, DepthFunc) X(DEPTHMASK, DepthMask) X(DISABLE, Disable) \
    X(DRAWARRAYS, DrawArrays) X(DRAWARRAYSINSTANCED, DrawArraysInstanced) X(DRAWBUFFER, DrawBuffer) X(DRAWBUFFERS, DrawBuffers) X(DRAWELEMENTS, DrawElements) \
    X(DRAWELEMENTSINSTANCED, DrawElementsInstanced) X(ENABLE, Enable) X(ENABLEVERTEXATTRIBARRAY, EnableVertexAttribArray) X(FINISH, Finish) X(FRAMEBUFFERRENDERBUFFER, FramebufferRenderbuffer) \
    X(FRAMEBUFFERTEXTURE2D, FramebufferTexture2D) X(FRAMEBUFFERTEXTURELAYER, FramebufferTextureLayer) X(GENBUFFERS, GenBuffers) X(GENERATEMIPMAP, GenerateMipmap) \
    X(GENFRAMEBUFFERS, GenFramebuffers) X(GENRENDERBUFFERS, GenRenderbuffers) X(GENSAMPLERS, GenSamplers) X(GENTEXTURES, GenTextures) X(GENVERTEXARRAYS, GenVertexArrays) \
    X(GETERROR, GetError) X(GETFLOATV, GetFloatv) X(GETPROGRAMINFOLOG, GetProgramInfoLog) X(GETPROGRAMIV, GetProgramiv) X(GETSHADERINFOLOG, GetShaderInfoLog) X(GETSHADERIV, GetShaderiv) \
    X(GETSTRING, GetString) X(GETTEXIMAGE, GetTexImage) X(GETUNIFORMLOCATION, GetUniformLocation) X(LINKPROGRAM, LinkProgram) X(PIXELSTOREI, PixelStorei) X(POLYGONOFFSET, PolygonOffset) \
    X(READBUFFER, ReadBuffer) X(SCISSOR, Scissor) X(READPIXELS, ReadPixels) X(RENDERBUFFERSTORAGEMULTISAMPLE, RenderbufferStorageMultisample) X(SAMPLERPARAMETERI, SamplerParameteri) X(SAMPLERPARAMETERFV, SamplerParameterfv) \
    X(SHADERSOURCE, ShaderSource) X(TEXIMAGE2D, TexImage2D) X(TEXIMAGE3D, TexImage3D) X(TEXPARAMETERF, TexParameterf) X(TEXPARAMETERI, TexParameteri) X(TEXPARAMETERFV, TexParameterfv) \
    X(UNIFORM1F, Uniform1f) X(UNIFORM1FV, Uniform1fv) X(UNIFORM1I, Uniform1i) X(UNIFORM2F, Uniform2f) X(UNIFORM3F, Uniform3f) X(UNIFORM3FV, Uniform3fv) X(UNIFORM4F, Uniform4f) X(UNIFORM4FV, Uniform4fv) \
    X(UNIFORMMATRIX4FV, UniformMatrix4fv) X(USEPROGRAM, UseProgram) X(VERTEXATTRIBDIVISOR, VertexAttribDivisor) X(VERTEXATTRIBPOINTER, VertexAttribPointer) X(VIEWPORT, Viewport)

#define X(T, N) extern PFNGL##T##PROC gl##N;
GL_FUNCTIONS(X)
#undef X

void loadGL(void* (*getProc)(const char*));
void* extraGL(const char* name);   // a function that not every driver has, or null

// A shader program. set() looks a name up by its text, which is quick enough for the few hundred calls of a frame.
struct Program {
    GLuint id = 0;
    void load(const std::string& vert, const std::string& frag, const std::string& defines = "");
    void use() const { glUseProgram(id); }
    int loc(const char* n) const { return glGetUniformLocation(id, n); }
    void set(const char* n, int v) const { glUniform1i(loc(n), v); }
    void set(const char* n, float v) const { glUniform1f(loc(n), v); }
    void set(const char* n, vec2 v) const { glUniform2f(loc(n), v.x, v.y); }
    void set(const char* n, vec3 v) const { glUniform3f(loc(n), v.x, v.y, v.z); }
    void set(const char* n, vec4 v) const { glUniform4f(loc(n), v.x, v.y, v.z, v.w); }
    void set(const char* n, const mat4& m) const { glUniformMatrix4fv(loc(n), 1, GL_FALSE, m.m); }
};
std::string shaderFolder();
void bindTexture(int unit, GLuint tex, GLenum target = GL_TEXTURE_2D);
