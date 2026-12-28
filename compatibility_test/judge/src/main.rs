//! `business_judge FILE`: the real Rust hero_business, on a store of its own, at its standard socket.
//! It is the judge: what it answers is right by definition.

#[tokio::main]
async fn main() {
    let Some(file) = std::env::args().nth(1) else {
        eprintln!("business_judge FILE");
        std::process::exit(2);
    };
    herolib_core::secrets::set("HERO_BUSINESS_OSIS_MODE", "sqlite");
    herolib_core::secrets::set("HERO_BUSINESS_OSIS_PATH", &file);
    hero_business_server::run(hero_lifecycle::stamp!()).await.unwrap();
}
