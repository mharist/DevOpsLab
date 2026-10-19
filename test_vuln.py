import subprocess

def test_vuln(user_input):
    eval(user_input)
    subprocess.run(user_input, shell=True)
