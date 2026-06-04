#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
sys.path.append('backend')

from simple_docker_executor import simple_docker_executor

def test_all_languages():
    tests = [
        {
            'language': 'python',
            'code': '''
name = input("Enter your name: ")
print(f"Hello, {name}!")
'''
        },
        {
            'language': 'cpp',
            'code': '''
#include <iostream>
#include <string>
using namespace std;

int main() {
    string text, pattern;
    cout << "Enter text: ";
    getline(cin, text);
    cout << "Enter pattern: ";
    getline(cin, pattern);
    
    size_t pos = text.find(pattern);
    if (pos != string::npos) {
        cout << "Pattern found at index " << pos << endl;
    } else {
        cout << "Pattern not found" << endl;
    }
    return 0;
}
'''
        },
        {
            'language': 'java',
            'code': '''
import java.util.Scanner;

public class Code {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        System.out.print("Enter a number: ");
        int n = scanner.nextInt();
        System.out.println("You entered: " + n);
        scanner.close();
    }
}
'''
        },
        {
            'language': 'javascript',
            'code': '''
const readline = require('readline');
const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

rl.question('Enter your age: ', (age) => {
    console.log(`You are ${age} years old!`);
    rl.close();
});
'''
        },
        {
            'language': 'go',
            'code': '''
package main

import (
    "bufio"
    "fmt"
    "os"
)

func main() {
    reader := bufio.NewReader(os.Stdin)
    fmt.Print("Enter text: ")
    text, _ := reader.ReadString('\\n')
    fmt.Printf("You entered: %s", text)
}
'''
        }
    ]
    
    print("Testing all languages with Docker:")
    print("=" * 50)
    
    for test in tests:
        print(f"\nTesting {test['language'].upper()}:")
        result = simple_docker_executor.execute_interactive(test['code'], test['language'])
        
        if result['success']:
            print("SUCCESS")
            print("Output:")
            print(result['output'])
        else:
            print("FAILED")
            print(f"Error: {result['error']}")
        
        print("-" * 30)

if __name__ == "__main__":
    test_all_languages()