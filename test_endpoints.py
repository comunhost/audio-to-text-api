#!/usr/bin/env python3
"""
Test endpoints desde aquí para ver qué pasa
"""

import requests
import json

def test_endpoint(url, name):
    print(f"\n--- Testing {name}: {url} ---")
    try:
        response = requests.get(url, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print("JSON válido ✓")
                print(f"Keys: {list(data.keys()) if isinstance(data, dict) else 'Not dict'}")
                
                # Verificar si es OpenAPI válido
                if isinstance(data, dict):
                    if 'openapi' in data or 'swagger' in data:
                        print(f"OpenAPI version: {data.get('openapi', data.get('swagger', 'unknown'))}")
                        print("✓ Schema válido para import")
                    else:
                        print("✗ No es un schema OpenAPI válido")
                
                # Mostrar primeras líneas
                print("Contenido (primeras líneas):")
                content = json.dumps(data, indent=2)[:500]
                print(content + "..." if len(content) >= 500 else content)
                
            except json.JSONDecodeError:
                print("✗ No es JSON válido")
                print(f"Content: {response.text[:200]}...")
        else:
            print(f"✗ Error: {response.status_code}")
            print(f"Content: {response.text[:200]}")
            
    except Exception as e:
        print(f"✗ Error connecting: {e}")

def main():
    print("Verificando endpoints de schema...")
    
    endpoints = [
        ("https://audio.comunsoftia.com/minimal", "Minimal"),
        ("https://audio.comunsoftia.com/gpt", "GPT"),
        ("https://audio.comunsoftia.com/see", "See"),
        ("https://audio.comunsoftia.com/health", "Health Check"),
    ]
    
    for url, name in endpoints:
        test_endpoint(url, name)
    
    print("\n" + "="*60)
    print("DIAGNÓSTICO COMPLETO")
    print("="*60)
    print()
    print("Si los schemas muestran JSON válido pero GPT Builder")
    print("no los acepta, prueba esto:")
    print()
    print("1. IMPORTACIÓN MANUAL:")
    print("   - GPT Builder > Actions > Create new action")
    print("   - Copia/pega el schema directamente")
    print()
    print("2. VERIFICAR DOMINIO:")
    print("   - ¿Puedes abrir audio.comunsoftia.com en tu navegador?")
    print("   - ¿Aparece certificado SSL válido?")
    print()
    print("3. USAR SCHEMA MÁS SIMPLE:")
    print("   - OpenAPI 3.0.1 en lugar de 3.1.0")
    print("   - Solo un endpoint básico")
    print()
    print("4. PROBLEMA CONOCIDO DE GPT BUILDER:")
    print("   - A veces no puede importar desde dominios personales")
    print("   - Intenta crear la action manualmente")

if __name__ == "__main__":
    main()