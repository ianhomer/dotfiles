# Claude's safe defaults stop scripts reading your home directory, and user
# settings can't name the current directory, so allow it here
function claude --wraps claude --description "claude, reading only this directory"
    set -l args
    # Not from the home directory or above it, which would allow all of it
    if not string match -q -- (string trim -r -c / -- $PWD)"/*" $HOME/
        set args --settings (jq -nc --arg dir $PWD \
            '{sandbox: {filesystem: {allowRead: [$dir]}}}')
    end
    command claude $args $argv
end
