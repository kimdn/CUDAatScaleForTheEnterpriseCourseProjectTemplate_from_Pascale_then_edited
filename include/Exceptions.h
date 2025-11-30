#ifndef EXCEPTIONS_H
#define EXCEPTIONS_H

#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <cuda_runtime.h>
#include <npp.h>

#ifndef NPP_ASSERT_MSG
#define NPP_ASSERT_MSG(C, MSG) NPP_ASSERT(C)
#endif

namespace npp
{

    class Exception : public std::exception
    {
    public:
        Exception(const std::string &msg, const std::string &file, int line)
            : msg_(msg), file_(file), line_(line)
        {
            std::stringstream ss;
            ss << file_ << ":" << line_ << ": " << msg_;
            full_msg_ = ss.str();
        }
        ~Exception() throw() {}
        const char *what() const throw() { return full_msg_.c_str(); }
        const std::string &toString() const { return full_msg_; }

        friend std::ostream &operator<<(std::ostream &os, const Exception &ex)
        {
            os << ex.toString();
            return os;
        }

    private:
        std::string msg_;
        std::string file_;
        int line_;
        std::string full_msg_;
    };

} // namespace npp

#define NPP_ASSERT(C)                                                          \
    do                                                                         \
    {                                                                          \
        if (!(C))                                                              \
            throw npp::Exception(#C " assertion failed!", __FILE__, __LINE__); \
    } while (0)
#define NPP_CHECK_CUDA(S)                                                    \
    do                                                                       \
    {                                                                        \
        cudaError_t e = (S);                                                 \
        if (e != cudaSuccess)                                                \
            throw npp::Exception(cudaGetErrorString(e), __FILE__, __LINE__); \
    } while (0)
#define NPP_CHECK_NPP(S)                                           \
    do                                                             \
    {                                                              \
        NppStatus e = (S);                                         \
        if (e != NPP_SUCCESS)                                      \
            throw npp::Exception("NPP Error", __FILE__, __LINE__); \
    } while (0)

#endif
