#
# Slim image for dotfile validation
#
FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
COPY config/apt/test-install.txt /tmp/apt-packages.txt
RUN apt update
RUN xargs apt install -y < /tmp/apt-packages.txt
RUN groupadd us && \
    useradd -m -g us me
RUN mkdir /etc/sudoers.d
RUN echo "me ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/me
RUN mkdir /home/me/dotfiles/
COPY . /home/me/dotfiles
USER me
RUN rm ~/.bashrc
# Only include shim and stow dotfile modules when dotme runs
RUN /home/me/dotfiles/bin/dotme -i "shim|stow"
RUN /home/me/dotfiles/start

WORKDIR /home/me

