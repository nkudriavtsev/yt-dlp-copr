# This specfile is licensed under:
# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Fedora Project Authors
# SPDX-FileCopyrightText: 2022 Maxwell G <gotmax@e.email>
# License text: https://spdx.org/licenses/MIT.html

%bcond_without tests

%global forgeurl https://github.com/yt-dlp/yt-dlp
Version:        2026.07.04
%forgemeta

Name:           yt-dlp
Release:        %autorelease
Summary:        A command-line program to download videos from online video platforms

License:        Unlicense
URL:            %{forgeurl}
Source:         %{forgesource}

# Needed for compatibility with Fedora <= 44
Patch:          0002-Restore-compatibility-with-pytest-9.patch

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  pandoc
BuildRequires:  python3-devel
BuildRequires:  tomcli

%if %{with tests}
# Needed for %%check
BuildRequires:  %{py3_dist pytest}
%endif

Requires:       yt-dlp+default = %{?epoch:%{epoch}:}%{version}-%{release}

# ffmpeg-free is now available in Fedora.
Recommends:     /usr/bin/ffmpeg
Recommends:     /usr/bin/ffprobe

Suggests:       python3dist(keyring)

# START: Remove in Fedora 46
Provides:       yt-dlp-bash-completion = %{version}-%{release}
Obsoletes:      yt-dlp-bash-completion < 2025.09.26-2

Provides:       yt-dlp-fish-completion = %{version}-%{release}
Obsoletes:      yt-dlp-fish-completion < 2025.09.26-2

Provides:       yt-dlp-zsh-completion = %{version}-%{release}
Obsoletes:      yt-dlp-zsh-completion < 2025.09.26-2
# END: Remove in Fedora 46

%description
yt-dlp is a command-line program to download videos from many different online
video platforms, such as youtube.com. The project is a fork of youtube-dl with
additional features and fixes.


%prep
%autosetup -p1

# TODO: Figure out https://bugzilla.redhat.com/show_bug.cgi?id=2405578
# Users can configure JS challenges manually for now.
tomcli set pyproject.toml arrays delitem \
    project.optional-dependencies.default 'yt-dlp-ejs.*'

# Remove -s from shebang so users can install extra deps or plugins (or yt-dlp-ejs) using pip.
%undefine _py3_shebang_s

# Remove unnecessary shebangs
find -type f ! -executable -name '*.py' -print -exec sed -i -e '1{\@^#!.*@d}' '{}' +


%generate_buildrequires
%pyproject_buildrequires -x default,secretstorage


%build
# Docs and shell completions
make yt-dlp.1 completion-bash completion-zsh completion-fish

# Docs and shell completions are also included in the wheel.
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files yt_dlp


%check
%if %{with tests}
# test_ssl_error and test_remove_logging_handler are removed due below errors:
# FAILED test/test_networking.py::TestHTTPRequestHandler::test_ssl_error[Urllib] - AssertionError: Regex pattern did not match.
# FAILED test/test_networking.py::TestHTTPRequestHandler::test_ssl_error[Requests] - AssertionError: Regex pattern did not match.
# FAILED test/test_networking.py::TestRequestHandlerMisc::test_remove_logging_handler[Requests-urllib3] - assert 2 == 1
# FAILED test/test_networking.py::TestRequestHandlerMisc::test_remove_logging_handler[Websockets-websockets.client] - AssertionError: assert 1 == 0
# FAILED test/test_networking.py::TestRequestHandlerMisc::test_remove_logging_handler[Websockets-websockets.server] - AssertionError: assert 1 == 0
%pytest -k "not download and not test_verify_cert[Websockets] and not test_ssl_error and not test_remove_logging_handler"
%endif


%files -f %{pyproject_files}
%doc README.md
%license LICENSE
%{_bindir}/yt-dlp
%{_mandir}/man1/yt-dlp.1*
%{bash_completions_dir}/yt-dlp
%{fish_completions_dir}/yt-dlp.fish
%{zsh_completions_dir}/_yt-dlp


%pyproject_extras_subpkg -n yt-dlp default secretstorage


%changelog
%autochangelog
