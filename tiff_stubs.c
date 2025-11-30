// tiff_stubs.c
// Minimal stubs to satisfy FreeImage's dependency on libtiff.
// Do NOT use TIFF images with this build.

#ifdef __cplusplus
extern "C"
{
#endif

    void TIFFHashSetNew(void)
    {
    }
    void TIFFHashSetSize(void) {}
    void TIFFHashSetDestroy(void) {}
    void TIFFHashSetLookup(void) {}
    void TIFFHashSetRemove(void) {}
    void TIFFHashSetInsert(void) {}

#ifdef __cplusplus
}
#endif
