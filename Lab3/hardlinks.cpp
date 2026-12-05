#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>

#include <openssl/sha.h>
#include <sys/stat.h>
#include <unistd.h>

namespace fs = std::filesystem;

std::string sha1_file(const std::string &path)
{
    std::ifstream in(path, std::ios::binary);
    if (!in)
        return "";

    std::stringstream ss;
    ss << in.rdbuf();
    std::string data = ss.str();

    unsigned char hash[SHA_DIGEST_LENGTH];
    SHA1((const unsigned char *)data.data(), data.size(), hash);

    std::string result;
    char hex[3];
    for (int i = 0; i < SHA_DIGEST_LENGTH; i++) {
        sprintf(hex, "%02x", hash[i]);
        result += hex;
    }
    return result;
}

int main(int argc, char *argv[])
{
    if (argc != 2) {
        std::cerr << "Использование: " << argv[0] << " <каталог>\n";
        return 1;
    }
    if (!fs::is_directory(argv[1])) {
        std::cerr << "Ошибка: " << argv[1] << " не является каталогом\n";
        return 1;
    }

    std::map<std::string, std::string> files;
    int count = 0;

    for (const auto &entry : fs::recursive_directory_iterator(argv[1], fs::directory_options::skip_permission_denied)) {
        if (!entry.is_regular_file() || entry.is_symlink())
            continue;

        std::string path = entry.path().string();
        std::string hash = sha1_file(path);
        if (hash.empty())
            continue;

        if (files.count(hash) == 0) {
            files[hash] = path;
            continue;
        }

        std::string orig = files[hash];
        if (fs::equivalent(orig, path))
            continue;

        struct stat a, b;
        stat(orig.c_str(), &a);
        stat(path.c_str(), &b);
        if (a.st_dev != b.st_dev)
            continue;

        if (unlink(path.c_str()) == 0 && link(orig.c_str(), path.c_str()) == 0) {
            std::cout << path << " -> " << orig << "\n";
            count++;
        }
    }

    std::cout << "Заменено на жёсткие ссылки: " << count << "\n";
    return 0;
}
