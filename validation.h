#ifndef VALIDATION_H
#define VALIDATION_H

#include <iostream>
#include <string>
#include <regex>
#include <sstream>
#include <iomanip>
#include <ctime>
#include <cctype>

inline std::string readLine(const std::string& prompt)
{
    std::string value;
    std::cout << prompt;
    std::getline(std::cin, value);
    return value;
}

inline bool validPersonName(const std::string& s)
{
    return !s.empty() && std::regex_match(s, std::regex("[A-Za-z][A-Za-z .'-]*"));
}

inline std::string readPersonName(const std::string& prompt)
{
    while (true) {
        std::string s = readLine(prompt);
        if (validPersonName(s)) return s;
        std::cout << "Invalid name. Use letters, spaces, apostrophes, dots or hyphens only.\n";
    }
}

inline bool validCity(const std::string& s)
{
    return !s.empty() && std::regex_match(s, std::regex("[A-Za-z][A-Za-z .'-]*"));
}

inline std::string readCity(const std::string& prompt)
{
    while (true) {
        std::string s = readLine(prompt);
        if (validCity(s)) return s;
        std::cout << "Invalid city. Use letters, spaces, apostrophes, dots or hyphens only.\n";
    }
}

inline std::string readBloodGroup(const std::string& prompt)
{
    const std::string groups[] = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"};
    while (true) {
        std::string s = readLine(prompt);
        for (char& c : s) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
        for (const auto& g : groups) if (s == g) return s;
        std::cout << "Invalid blood group. Enter A+, A-, B+, B-, AB+, AB-, O+ or O-.\n";
    }
}

inline std::string readPhone(const std::string& prompt)
{
    while (true) {
        std::string s = readLine(prompt);
        if (std::regex_match(s, std::regex("[6-9][0-9]{9}"))) return s;
        std::cout << "Invalid contact number. Enter a 10-digit Indian mobile number starting with 6-9.\n";
    }
}

inline std::string readGender()
{
    while (true) {
        std::string s = readLine("Enter Gender (Male/Female/Other): ");
        for (char& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        if (s == "male") return "Male";
        if (s == "female") return "Female";
        if (s == "other") return "Other";
        std::cout << "Invalid gender. Enter Male, Female or Other.\n";
    }
}

inline int readInteger(const std::string& prompt, int minimum, int maximum)
{
    while (true) {
        std::string s = readLine(prompt);
        std::stringstream ss(s);
        int value;
        char extra;
        if ((ss >> value) && !(ss >> extra) && value >= minimum && value <= maximum)
            return value;
        std::cout << "Invalid number. Enter a whole number between " << minimum
                  << " and " << maximum << ".\n";
    }
}

inline bool validDate(const std::string& s)
{
    if (!std::regex_match(s, std::regex("[0-9]{2}-[0-9]{2}-[0-9]{4}"))) return false;
    int d = std::stoi(s.substr(0, 2));
    int m = std::stoi(s.substr(3, 2));
    int y = std::stoi(s.substr(6, 4));
    if (y < 1900 || y > 2100 || m < 1 || m > 12) return false;
    int days[] = {31, (y % 400 == 0 || (y % 4 == 0 && y % 100 != 0)) ? 29 : 28,
                  31,30,31,30,31,31,30,31,30,31};
    return d >= 1 && d <= days[m - 1];
}

inline std::string readDate(const std::string& prompt)
{
    while (true) {
        std::string s = readLine(prompt);
        if (validDate(s)) return s;
        std::cout << "Invalid date. Enter a real date in DD-MM-YYYY format.\n";
    }
}

inline std::string readHospitalName()
{
    while (true) {
        std::string s = readLine("Enter Hospital Name: ");
        if (!s.empty() && std::regex_match(s, std::regex("[A-Za-z0-9][A-Za-z0-9 .,'&()/-]*")))
            return s;
        std::cout << "Invalid hospital name. Use letters, numbers and common punctuation.\n";
    }
}

#endif
