import os
import sys
import random
import string
import base64
import marshal
import zlib
import hashlib
import time
import json
import subprocess
from pathlib import Path

class XsObfuscator:
    def __init__(self):
        self.methods = {
            'xor': self._xor_encrypt,
            'base64': self._base64_encrypt,
            'aes': self._aes_encrypt,
            'rot13': self._rot_encrypt,
            'hex': self._hex_encrypt,
            'zlib': self._zlib_encrypt,
            'b85': self._base85_encrypt,
            'bz2': self._bz2_encrypt,
            'caesar': self._caesar_encrypt,
            'vigenere': self._vigenere_encrypt,
            'reverse': self._reverse_encrypt,
            'custom': self._custom_encrypt
        }
        
        self.output_dir = "/storage/emulated/0/hasil"
        
        # Warna terminal
        self.R = '\033[91m'
        self.G = '\033[92m'
        self.Y = '\033[93m'
        self.B = '\033[94m'
        self.M = '\033[95m'
        self.C = '\033[96m'
        self.W = '\033[97m'
        self.X = '\033[0m'
        
        # Check dependencies
        self._install_deps()
    
    def _install_deps(self):
        """Install dependencies jika belum ada"""
        try:
            import cryptography
        except ImportError:
            print(f"{self.Y}[*] Installing cryptography...{self.X}")
            subprocess.run([sys.executable, "-m", "pip", "install", "cryptography", "--quiet"])
        
        try:
            from Crypto.Cipher import AES
        except ImportError:
            print(f"{self.Y}[*] Installing pycryptodome...{self.X}")
            subprocess.run([sys.executable, "-m", "pip", "install", "pycryptodome", "--quiet"])
    
    def _print_banner(self):
        banner = f"""{self.C}
⣿⣿⣿⣿⣿⣿⡿⠛⠉⣁⣶⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠋⠻⣿⣿⣿⣧⣔⡉⠛⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⡿⠛⠡⣀⣴⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣇⠀⠙⠿⣿⠉⠻⣿⡟⠁⢀⡄⠘⢿⠉⠻⠟⠁⢱⣮⡀⠪⢙⢿⣿⣿⣿⣿⣿⣿
⣿⡿⠋⢀⣴⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠩⠆⠀⠀⠀⠀⠀⠀⣼⣿⣿⣷⣄⠂⡙⢿⣿⣿⣿⣿
⣿⠃⣠⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⣤⣀⡈⠀⠀⠂⠁⠀⠀⠀⣀⣠⣴⡻⢿⣿⣿⣿⣿⣷⡄⠂⡙⢿⣿⣿
⣷⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣾⣿⣿⣿⣿⣿⣿⣿⡘⢿⣿⣿⣿⣿⣿⣦⡐⠠⢻⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣧⢈⣿⣻⣿⣿⣿⣿⣷⣌⠠⢿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡏⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣧⠘⣿⣝⣿⣿⣿⣿⣟⣆⠢
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠐⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣇⠈⢿⢸⣿⣿⣿⣿⣿⣷
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠋⡀⣿⣿⣿⣿⣿⣿⣿⣿⡏⣿⢻⢿⣿⣿⣿⣿⡄⠘⣽⢻⣿⣿⣿⣿⣾
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿⡟⢠⢰⠟⠁⢹⣿⣿⣿⣿⣿⡇⣿⣾⡏⠉⠻⢿⣿⣅⠂⢸⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⣟⣿⣿⣿⣿⡿⣿⠟⠀⠃⢀⣠⣶⣿⣯⣿⣿⣿⣿⡇⣿⣿⣹⣷⣤⣀⡉⡉⡃⢸⠀⢾⢻⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇⣿⣿⣿⣿⣟⣟⠟⣠⣿⢠⣿⣿⣿⣿⣿⣿⣿⣿⣯⠇⣿⣿⣿⣿⣿⣿⡿⣿⢡⢞⡀⢽⣼⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇⡿⠏⠿⠉⠹⠎⣰⣿⡇⠾⠉⡿⣿⣿⠿⢿⡿⡿⠀⡿⢿⡿⣿⢿⣿⣿⡏⣇⢿⡀⢾⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⡿⣿⣿⣿⣿⣿⢾⡃⣴⣆⠀⠀⠀⠈⠙⠻⣷⣶⣶⣶⣶⣶⣺⣶⣶⣶⣷⣶⣶⣶⣶⣶⣶⡢⠒⠀⠈⠁⢀⠀⣎⡉⠉⡙
⣿⣿⣿⣿⣿⣿⠥⣿⣿⣿⣿⣿⣻⡅⢿⣿⣦⡀⠀⠀⠀⠀⠈⠛⢿⢋⣵⢟⣾⡿⠟⣿⣿⣻⢟⢿⡿⠟⠁⠀⠀⠀⢀⣴⡏⠀⣾⡻⣟⣷
⣿⣿⣿⣿⡯⠃⠀⣿⣿⣿⣿⠿⡜⣃⢸⣧⢿⠿⠦⠄⠀⠀⠀⠀⠀⠙⢯⠝⣉⣴⡿⣏⣥⢻⠫⠋⠀⠀⠀⠀⠀⢴⡿⢻⠇⠀⣧⢿⡽⣾
⣿⣿⡿⡏⣠⣾⠀⣿⣿⣿⣿⡌⢳⢽⠈⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣞⡝⣦⣳⢟⡮⢋⣰⡀⠀⠀⠀⠀⠀⠀⠈⠘⠂⠰⡹⢯⡞⣽
⣿⣿⠶⡁⣿⣿⠀⣿⣿⣿⣿⣜⡀⢣⡄⠀⠀⠀⠀⠀⠀⣀⣀⢀⣤⡾⣛⣴⢺⡱⣏⢏⡔⣭⢮⠛⣢⣤⣀⠀⠀⠀⠀⠀⠀⠀⣓⣯⡝⣾
⣿⣟⡆⡇⢿⣿⠀⣿⣿⣿⣿⣒⡷⠈⠻⡘⢂⣴⢾⣟⠿⢊⣴⡿⠏⣴⣿⡾⢏⣰⣾⣿⡿⢎⣡⡾⣵⠋⣌⢿⣔⡦⢄⣀⣠⠀⢰⣯⡝⣶
⣿⣯⣟⣷⠈⠷⢀⣿⣿⣿⣿⣒⠀⡄⢠⡈⠘⠱⠷⠩⣜⣻⣯⣥⣾⣿⣿⣥⣾⣿⣿⣿⣷⣦⡻⢉⣴⣾⡻⡟⣠⢕⠯⠻⠡⠄⠐⣯⡞⣼
⣿⣿⢾⡝⢠⠀⢸⣿⣿⣿⣿⣏⠀⢹⡘⣿⡈⣷⡄⠹⣽⣿⣿⠿⠹⠿⢍⣍⡙⠉⠉⠛⠛⠛⠻⢿⣿⣽⡿⠋⣉⢃⣤⡆⢦⠀⠀⢿⡜⣿
⣿⣿⢯⠃⠆⠀⢸⣿⣿⣿⣿⠃⠀⣾⣿⣿⣷⢸⣿⡆⢹⣿⣇⠐⠿⣿⣿⣿⣿⣿⣿⣿⡿⠍⠀⣸⣿⡟⢠⣾⡏⣼⣟⣰⠏⠀⠀⡹⢞⡿
⣿⣿⢋⠜⠀⡀⣼⣿⣿⣿⣿⢳⣄⠈⢻⣿⣿⣿⣿⣷⡀⠹⣿⣷⣶⣴⣬⣭⣿⣯⣤⣥⣴⣶⣾⡿⠋⣰⣿⣿⣷⣿⣿⣿⠀⠀⠁⢘⢻⢹
⣿⠏⠌⠀⡀⢠⢽⣿⣿⣿⣟⡎⡇⠀⠀⠻⣿⣿⣿⣿⣷⠀⠻⠿⢿⣿⣿⣿⣿⣿⣿⣿⠿⠟⢉⠀⣼⣿⣿⣿⣿⣿⠟⠁⠀⡀⠂⢧⠃⣿
⡿⠃⠀⠂⠀⣾⣸⣿⣿⣿⣞⣷⠃⠀⠀⢀⠙⠿⠿⠿⠟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠐⠛⠀⠘⢿⣿⡿⠟⠁⠀⠠⠐⠀⡰⠁⢐⣿
{self.X}
{self.Y}{'='*60}
{self.M}╔{'═'*58}╗
║{self.C}       XsDeep Obfuscator v3.0 - Ultimate     {self.M}║
║{self.G}     12 Methods | Auto-Install | Lua/Python  {self.M}║
╚{'═'*58}╝
{self.Y}{'='*60}{self.X}
"""
        print(banner)
        print(f"{self.B}[i] Output Directory: {self.output_dir}{self.X}")
    
    def _xor_encrypt(self, data, key="XSTTK2024"):
        """XOR Encryption"""
        return ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(data))
    
    def _base64_encrypt(self, data, key=None):
        """Base64 Encode"""
        return base64.b64encode(data.encode()).decode()
    
    def _aes_encrypt(self, data, key="XSTTK32BYTEKEYFORAES256!!"):
        """AES-256 Encryption"""
        try:
            from Crypto.Cipher import AES
            from Crypto.Util.Padding import pad
            
            key = key.ljust(32)[:32].encode()
            cipher = AES.new(key, AES.MODE_CBC)
            ct_bytes = cipher.encrypt(pad(data.encode(), AES.block_size))
            return base64.b64encode(cipher.iv + ct_bytes).decode()
        except:
            # Fallback to XOR if AES not available
            return self._xor_encrypt(data, key)
    
    def _rot_encrypt(self, data, key="13"):
        """ROT13/Rotation Cipher"""
        rot = int(key) if key.isdigit() else 13
        result = []
        for char in data:
            if 'a' <= char <= 'z':
                result.append(chr((ord(char) - ord('a') + rot) % 26 + ord('a')))
            elif 'A' <= char <= 'Z':
                result.append(chr((ord(char) - ord('A') + rot) % 26 + ord('A')))
            else:
                result.append(char)
        return ''.join(result)
    
    def _hex_encrypt(self, data, key=None):
        """Hex Encoding"""
        return data.encode().hex()
    
    def _zlib_encrypt(self, data, key=None):
        """Zlib Compression"""
        return base64.b64encode(zlib.compress(data.encode(), 9)).decode()
    
    def _base85_encrypt(self, data, key=None):
        """Base85 Encoding"""
        return base64.b85encode(data.encode()).decode()
    
    def _bz2_encrypt(self, data, key=None):
        """BZ2 Compression"""
        import bz2
        return base64.b64encode(bz2.compress(data.encode(), 9)).decode()
    
    def _caesar_encrypt(self, data, key="3"):
        """Caesar Cipher"""
        shift = int(key) if key.isdigit() else 3
        result = []
        for char in data:
            if char.isalpha():
                ascii_offset = ord('a') if char.islower() else ord('A')
                result.append(chr((ord(char) - ascii_offset + shift) % 26 + ascii_offset))
            else:
                result.append(char)
        return ''.join(result)
    
    def _vigenere_encrypt(self, data, key="XSDEEP"):
        """Vigenere Cipher"""
        result = []
        key = key.upper()
        key_index = 0
        for char in data:
            if char.isalpha():
                ascii_offset = ord('a') if char.islower() else ord('A')
                key_char = ord(key[key_index % len(key)]) - ord('A')
                result.append(chr((ord(char) - ascii_offset + key_char) % 26 + ascii_offset))
                key_index += 1
            else:
                result.append(char)
        return ''.join(result)
    
    def _reverse_encrypt(self, data, key=None):
        """Reverse String"""
        return data[::-1]
    
    def _custom_encrypt(self, data, key=None):
        """Custom Multi-layer Encryption"""
        # Layer 1: Base64
        encrypted = base64.b64encode(data.encode()).decode()
        # Layer 2: XOR
        key = key or "CUSTOMKEY123"
        encrypted = ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(encrypted))
        # Layer 3: Hex
        encrypted = encrypted.encode().hex()
        return encrypted
    
    def obfuscate_code(self, code, method='xor', layers=3, key=None, lang='python'):
        """Main obfuscation function"""
        
        print(f"\n{self.Y}[*] Starting obfuscation...{self.X}")
        print(f"{self.C}├─ Language: {lang.upper()}")
        print(f"├─ Method: {method.upper()}")
        print(f"├─ Layers: {layers}")
        print(f"└─ Key: {key if key else 'AUTO-GENERATED'}{self.X}")
        
        # Generate random key if not provided
        if not key:
            key = hashlib.sha256(str(time.time()).encode()).hexdigest()[:16]
        
        # Apply encryption layers
        encrypted = code
        layer_history = []
        
        for layer in range(layers):
            # For multi-layer, rotate through methods
            if layers > 1:
                method_list = list(self.methods.keys())
                current_method = method_list[(layer + method_list.index(method)) % len(method_list)]
            else:
                current_method = method
            
            encrypted = self.methods[current_method](encrypted, key)
            layer_history.append(current_method)
            
            print(f"{self.G}[+] Layer {layer+1}: {current_method.upper()} applied{self.X}")
        
        # Generate final obfuscated code
        if lang == 'python':
            return self._generate_python_loader(encrypted, method, layers, key, layer_history)
        else:
            return self._generate_lua_loader(encrypted, method, layers, key)
    
    def _generate_python_loader(self, encrypted_data, method, layers, key, layer_history):
        """Generate Python loader with decryption"""
        
        loader = f'''#!/usr/bin/env python3
# ================================================
# XsDeep Obfuscated Python Code
# Obfuscation Method: {method.upper()}
# Layers: {layers} | Layer Order: {', '.join(layer_history).upper()}
# Key: {key}
# Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}
# ================================================

import base64
import zlib
import hashlib
import time

class XsDecoder:
    def __init__(self):
        self.key = "{key}"
        self.layer_history = {layer_history}
    
    def decode_xor(self, data):
        """Decode XOR encryption"""
        return ''.join(chr(ord(c) ^ ord(self.key[i % len(self.key)])) for i, c in enumerate(data))
    
    def decode_base64(self, data):
        """Decode Base64"""
        return base64.b64decode(data).decode()
    
    def decode_hex(self, data):
        """Decode Hex"""
        return bytes.fromhex(data).decode()
    
    def decode_zlib(self, data):
        """Decode Zlib"""
        return zlib.decompress(base64.b64decode(data)).decode()
    
    def decode_rot13(self, data):
        """Decode ROT13"""
        result = []
        for char in data:
            if 'a' <= char <= 'z':
                result.append(chr((ord(char) - ord('a') - 13) % 26 + ord('a')))
            elif 'A' <= char <= 'Z':
                result.append(chr((ord(char) - ord('A') - 13) % 26 + ord('A')))
            else:
                result.append(char)
        return ''.join(result)
    
    def decode_caesar(self, data):
        """Decode Caesar (shift 3)"""
        result = []
        for char in data:
            if char.isalpha():
                ascii_offset = ord('a') if char.islower() else ord('A')
                result.append(chr((ord(char) - ascii_offset - 3) % 26 + ascii_offset))
            else:
                result.append(char)
        return ''.join(result)
    
    def decode_vigenere(self, data):
        """Decode Vigenere"""
        result = []
        key = "{key}".upper()
        key_index = 0
        for char in data:
            if char.isalpha():
                ascii_offset = ord('a') if char.islower() else ord('A')
                key_char = ord(key[key_index % len(key)]) - ord('A')
                result.append(chr((ord(char) - ascii_offset - key_char) % 26 + ascii_offset))
                key_index += 1
            else:
                result.append(char)
        return ''.join(result)
    
    def decode_reverse(self, data):
        """Decode Reverse"""
        return data[::-1]
    
    def decode_b85(self, data):
        """Decode Base85"""
        return base64.b85decode(data).decode()
    
    def decode_bz2(self, data):
        """Decode BZ2"""
        import bz2
        return bz2.decompress(base64.b64decode(data)).decode()
    
    def decode_aes(self, data):
        """Decode AES"""
        try:
            from Crypto.Cipher import AES
            from Crypto.Util.Padding import unpad
            
            key = "{key}".ljust(32)[:32].encode()
            raw = base64.b64decode(data)
            iv, ct = raw[:16], raw[16:]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            return unpad(cipher.decrypt(ct), AES.block_size).decode()
        except:
            return data
    
    def execute(self):
        encrypted = """{encrypted_data}"""
        
        # Decryption mapping
        decode_map = {{
            'xor': self.decode_xor,
            'base64': self.decode_base64,
            'hex': self.decode_hex,
            'zlib': self.decode_zlib,
            'rot13': self.decode_rot13,
            'caesar': self.decode_caesar,
            'vigenere': self.decode_vigenere,
            'reverse': self.decode_reverse,
            'b85': self.decode_b85,
            'bz2': self.decode_bz2,
            'aes': self.decode_aes
        }}
        
        # Apply decryption in reverse order
        decrypted = encrypted
        for method in reversed(self.layer_history):
            if method in decode_map:
                decrypted = decode_map[method](decrypted)
        
        # Execute the decrypted code
        exec(decrypted)

if __name__ == "__main__":
    # Anti-debug check
    try:
        import sys
        if hasattr(sys, 'gettrace') and sys.gettrace() is not None:
            print("Debugger detected!")
            sys.exit(1)
        
        decoder = XsDecoder()
        decoder.execute()
    except Exception as e:
        print(f"Execution Error: {{e}}")
'''
        return loader
    
    def _generate_lua_loader(self, encrypted_data, method, layers, key):
        """Generate Lua loader"""
        
        lua_loader = f'''-- Lua Obfuscated by XsDeep
-- Method: {method.upper()} | Layers: {layers}
-- Key: {key}
-- Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}

local encrypted = [[{encrypted_data}]]
local key = "{key}"

local function decode(input)
    local result = input
    
    -- Decryption logic
    if "{method}" == "xor" then
        local output = ""
        for i = 1, #result do
            local byte = string.byte(result, i)
            local key_byte = string.byte(key, ((i-1) % #key) + 1)
            output = output .. string.char(bit32.bxor(byte, key_byte))
        end
        result = output
    
    elseif "{method}" == "base64" then
        -- Lua base64 decode
        local b='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
        result = string.gsub(result, '[^'..b..'=]', '')
        result = (result:gsub('.', function(x)
            if (x == '=') then return '' end
            local r,f='',(b:find(x)-1)
            for i=6,1,-1 do r=r..(f%2^i-f%2^(i-1)>0 and '1' or '0') end
            return r;
        end):gsub('%d%d%d?%d?%d?%d?%d?%d?', function(x)
            if (#x ~= 8) then return '' end
            local c=0
            for i=1,8 do c=c+(x:sub(i,i)=='1' and 2^(8-i) or 0) end
            return string.char(c)
        end))
    
    elseif "{method}" == "reverse" then
        result = string.reverse(result)
    
    elseif "{method}" == "rot13" then
        result = string.gsub(result, "%a", function(c)
            local offset = string.byte("A") <= string.byte(c) and string.byte(c) <= string.byte("Z") and 65 or 97
            return string.char((string.byte(c) - offset + 13) % 26 + offset)
        end)
    end
    
    return result
end

-- Execute decrypted code
local decrypted = decode(encrypted)
load(decrypted)()
'''
        return lua_loader
    
    def save_file(self, content, filename, lang='python'):
        """Save file to output directory"""
        os.makedirs(self.output_dir, exist_ok=True)
        
        if lang == 'python':
            if not filename.endswith('.py'):
                filename += '.py'
        elif lang == 'lua':
            if not filename.endswith('.lua'):
                filename += '.lua'
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            os.chmod(filepath, 0o755)
            print(f"{self.G}[✓] Saved to: {filepath}{self.X}")
            return filepath
        except Exception as e:
            print(f"{self.R}[!] Save error: {e}{self.X}")
            return None
    
    def create_deobfuscator(self, method, key, lang='python'):
        """Create standalone deobfuscator"""
        
        deobf = f'''#!/usr/bin/env python3
# XsDeep Deobfuscator
# Method: {method.upper()}
# Usage: python3 deobf.py <encrypted_file>

import sys
import base64

def deobfuscate_{method}(data, key="{key}"):
    """Deobfuscate {method} encrypted data"""
    
    result = data
    
    if "{method}" == "xor":
        result = ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(data))
    
    elif "{method}" == "base64":
        result = base64.b64decode(data).decode()
    
    elif "{method}" == "hex":
        result = bytes.fromhex(data).decode()
    
    elif "{method}" == "rot13":
        output = []
        for char in data:
            if 'a' <= char <= 'z':
                output.append(chr((ord(char) - ord('a') - 13) % 26 + ord('a')))
            elif 'A' <= char <= 'Z':
                output.append(chr((ord(char) - ord('A') - 13) % 26 + ord('A')))
            else:
                output.append(char)
        result = ''.join(output)
    
    elif "{method}" == "reverse":
        result = data[::-1]
    
    return result

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 deobf.py <encrypted_file>")
        sys.exit(1)
    
    try:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            encrypted = f.read()
        
        # Try to extract encrypted data between triple quotes
        import re
        match = re.search(r'"""(.*?)"""', encrypted, re.DOTALL)
        if match:
            encrypted = match.group(1)
        
        decrypted = deobfuscate_{method}(encrypted)
        
        print("{'='*60}")
        print("DECRYPTED CODE:")
        print("{'='*60}")
        print(decrypted)
        print("{'='*60}")
        
        # Save to file
        output_file = sys.argv[1] + ".decrypted.py"
        with open(output_file, 'w') as f:
            f.write(decrypted)
        print(f"Saved to: {{output_file}}")
        
    except Exception as e:
        print(f"Error: {{e}}")

if __name__ == "__main__":
    main()
'''
        
        return deobf
    
    def run(self):
        """Main interface"""
        os.system('clear')
        self._print_banner()
        
        # Language selection
        print(f"\n{self.C}[?] Select language:{self.X}")
        print(f"{self.Y}1. Python (recommended)")
        print(f"2. Lua{self.X}")
        
        lang_choice = input(f"\n{self.G}>>> Choice (1/2): {self.X}").strip()
        lang = 'python' if lang_choice in ['1', ''] else 'lua'
        
        # Method selection
        print(f"\n{self.C}[?] Available methods:{self.X}")
        methods = list(self.methods.keys())
        for i, method in enumerate(methods, 1):
            print(f"{self.Y}{i:2d}. {method.upper()}{self.X}")
        
        try:
            method_idx = int(input(f"\n{self.G}>>> Select method (1-12): {self.X}").strip()) - 1
            method = methods[method_idx % len(methods)]
        except:
            method = 'xor'
        
        # Layers
        try:
            layers = int(input(f"{self.G}>>> Layers (1-5, recommended 3): {self.X}").strip())
            layers = max(1, min(5, layers))
        except:
            layers = 3
        
        # Key
        key = input(f"{self.G}>>> Encryption key (Enter for auto): {self.X}").strip()
        if not key:
            key = hashlib.sha256(str(time.time()).encode()).hexdigest()[:16]
            print(f"{self.Y}[*] Using auto key: {key}{self.X}")
        
        # Get code
        print(f"\n{self.C}[?] Paste your {lang.upper()} code (Ctrl+D when done):{self.X}")
        print(f"{self.Y}{'-'*60}{self.X}")
        
        lines = []
        try:
            while True:
                try:
                    line = input()
                    lines.append(line)
                except EOFError:
                    break
                except KeyboardInterrupt:
                    print(f"\n{self.R}[!] Input cancelled{self.X}")
                    return
        except:
            pass
        
        code = '\n'.join(lines)
        
        if not code.strip():
            print(f"{self.R}[!] No code provided!{self.X}")
            return
        
        print(f"\n{self.Y}[*] Processing {len(code)} characters...{self.X}")
        
        # Obfuscate
        obfuscated = self.obfuscate_code(code, method, layers, key, lang)
        
        # Generate filename
        timestamp = int(time.time())
        filename = f"xsdeep_{lang}_{method}_{timestamp}"
        
        # Save main file
        main_file = self.save_file(obfuscated, filename, lang)
        
        # Generate and save deobfuscator
        print(f"\n{self.Y}[*] Generating deobfuscator...{self.X}")
        deobf = self.create_deobfuscator(method, key)
        deobf_file = self.save_file(deobf, f"deobf_{method}_{timestamp}", 'python')
        
        # Show summary
        print(f"\n{self.G}{'='*60}")
        print(f"{self.C}     OBFUSCATION COMPLETE!")
        print(f"{self.G}{'='*60}{self.X}")
        print(f"{self.B}[+] Language:    {lang.upper()}")
        print(f"[+] Method:      {method.upper()}")
        print(f"[+] Layers:      {layers}")
        print(f"[+] Key:         {key}")
        print(f"[+] Main file:   {main_file}")
        print(f"[+] Deobf file:  {deobf_file}")
        print(f"[+] File size:   {len(obfuscated):,} bytes")
        print(f"{self.G}{'='*60}{self.X}")
        
        # Copy to clipboard
        try:
            import pyperclip
            pyperclip.copy(obfuscated[:3000])
            print(f"\n{self.G}[✓] First 3000 chars copied to clipboard!{self.X}")
        except:
            try:
                subprocess.run(['termux-clipboard-set', obfuscated[:3000]], 
                             capture_output=True)
                print(f"\n{self.G}[✓] First 3000 chars copied to clipboard!{self.X}")
            except:
                pass
        
        # Run instructions
        print(f"\n{self.Y}[!] How to use:{self.X}")
        print(f"{self.C}1. Run obfuscated code: python {main_file}")
        print(f"2. Deobfuscate: python {deobf_file} {main_file}")
        print(f"3. All files saved to: {self.output_dir}{self.X}")

def main():
    """Entry point"""
    try:
        obf = XsObfuscator()
        obf.run()
    except KeyboardInterrupt:
        print(f"\n\n{chr(27)}[91m[!] Interrupted by user{chr(27)}[0m")
        sys.exit(0)
    except Exception as e:
        print(f"\n{chr(27)}[91m[!] Error: {e}{chr(27)}[0m")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
