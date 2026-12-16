from pathlib import Path
p=Path(__file__).with_name('derive.py')
s=p.read_text()
s=s.replace('def digest(p):',"""assert sha256((top/'PROTOCOL.md').read_bytes()).hexdigest()=='cd0ecd685b4fe195a04dc33b3df66f45e282704a2905259b24a9dafa6c44d0eb'
def digest(p):""")
s=s.replace("PINS[ADAPTER]=", "PINS[HERE/'target.py']='a9cc6566c45df8f2492fbc329be24c5e1817d262f8a9b289cf5e4bcd9ea8a0c9'\nPINS[ADAPTER]=")
s=s.replace('def objective(records):','''def target_digest():
    import target
    require(Path(target.__file__).resolve()==HERE/'target.py','Wrong helper')
    result=target.fingerprint(target.expected(TARGET))
    require(result['sha256']=='b0d1d581c1a8e8b5f2c765c08d6296326092482af4130cf0d574b3c710af8c5b','Target mismatch')
    return result

def objective(records,targets):''')
s=s.replace('target_sha256=sha(TARGET)',"target_sha256=sha(TARGET),target_helper_sha256=sha(HERE/'target.py'),training_targets=targets")
s=s.replace('    adapter()\n    require((c.DATASET','    adapter()\n    target_digest()\n    require((c.DATASET')
s=s.replace("        records=[]\n        stack.enter_context(adapter().staged", """        import target
        require(Path(target.__file__).resolve()==HERE/'target.py','Wrong helper')
        records,targets=[],[]
        edge=adapter()
        stack.enter_context(patch.object(edge,'adjusted_ssim',target.observed_adjustment(edge.adjusted_ssim,targets)))
        stack.enter_context(edge.staged""")
s=s.replace("objective(records))","objective(records,targets))").replace("gradient_node='SubBackward0')])","gradient_node='SubBackward0')],[target_digest()])")
s=s.replace('change("        print(\'CPU rehearsal PASS\'","        print(\'CPU rehearsal PASS\'")','')
p.write_text(s)
