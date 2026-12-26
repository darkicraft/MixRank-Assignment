let
    pkgs = (import (builtins.fetchTarball {
        url = "https://github.com/NixOS/nixpkgs/archive/1e69be93f90631933f1b6cb823bc985c152d2575.zip";
        sha256 = "1l2gfhv0j1fcfld8yclkp2qcq177v03li37rljv1gww4gyz4zk0w";
    }) { });
in pkgs.mkShell rec {
    name = "mixrank";
    shellHook = ''
        echo "MixRank shell ready. Run: fastapi dev main.py"
    '';
    buildInputs = (with pkgs; [
        bashInteractive
        (pkgs.python3.buildEnv.override {
            ignoreCollisions = true;
            extraLibs = with pkgs.python3Packages; [
                fastapi
                fastapi-cli
                uvicorn
                httpx
                httpx2
                pytest
            ];
        })
    ]);
}
